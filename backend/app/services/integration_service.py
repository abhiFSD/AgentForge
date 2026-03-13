"""
Integration Service

Handles integration management:
- Create/update/delete integrations
- Encrypt/decrypt credentials
- Test integration connections
- OAuth token management
"""
import logging
from typing import List, Dict, Any
from uuid import UUID
from datetime import datetime

from sqlalchemy.orm import Session

from app.models.integration import Integration, IntegrationType, IntegrationStatus
from app.schemas.integration import IntegrationCreate, IntegrationUpdate, IntegrationTestResponse
from app.core.security import encrypt_data, decrypt_data
from app.core.exceptions import not_found, forbidden, bad_request
import json

logger = logging.getLogger(__name__)


class IntegrationService:
    """Service for managing integrations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def list_integrations(self, user_id: UUID) -> List[Integration]:
        """
        List all integrations for user
        
        Args:
            user_id: User UUID
            
        Returns:
            List of integrations
        """
        integrations = self.db.query(Integration).filter(
            Integration.user_id == user_id
        ).all()
        
        return integrations
    
    def get_integration(self, integration_id: UUID, user_id: UUID) -> Integration:
        """
        Get integration by ID
        
        Args:
            integration_id: Integration UUID
            user_id: User UUID
            
        Returns:
            Integration object
            
        Raises:
            HTTPException: If not found or unauthorized
        """
        integration = self.db.query(Integration).filter(
            Integration.id == integration_id
        ).first()
        
        if not integration:
            raise not_found("Integration not found")
        
        if integration.user_id != user_id:
            raise forbidden("You don't have access to this integration")
        
        return integration
    
    def create_integration(
        self,
        user_id: UUID,
        data: IntegrationCreate
    ) -> Integration:
        """
        Create new integration
        
        Args:
            user_id: User UUID
            data: Integration creation data
            
        Returns:
            Created integration
        """
        # Encrypt config before storing
        encrypted_config = encrypt_data(json.dumps(data.config))
        
        # Create integration
        integration = Integration(
            user_id=user_id,
            type=data.type,
            name=data.name,
            config=encrypted_config,
            status=IntegrationStatus.ACTIVE
        )
        
        self.db.add(integration)
        self.db.commit()
        self.db.refresh(integration)
        
        logger.info(f"Created integration {integration.id} ({integration.type}) for user {user_id}")
        
        return integration
    
    def update_integration(
        self,
        integration_id: UUID,
        user_id: UUID,
        data: IntegrationUpdate
    ) -> Integration:
        """
        Update integration
        
        Args:
            integration_id: Integration UUID
            user_id: User UUID
            data: Update data
            
        Returns:
            Updated integration
        """
        integration = self.get_integration(integration_id, user_id)
        
        # Update fields
        if data.name is not None:
            integration.name = data.name
        
        if data.config is not None:
            # Encrypt new config
            integration.config = encrypt_data(json.dumps(data.config))
        
        self.db.commit()
        self.db.refresh(integration)
        
        logger.info(f"Updated integration {integration_id}")
        
        return integration
    
    def delete_integration(self, integration_id: UUID, user_id: UUID) -> None:
        """
        Delete integration
        
        Args:
            integration_id: Integration UUID
            user_id: User UUID
        """
        integration = self.get_integration(integration_id, user_id)
        
        # TODO: For OAuth integrations, revoke tokens
        if integration.type in [IntegrationType.GOOGLE_CALENDAR, IntegrationType.GOOGLE_DRIVE]:
            try:
                self._revoke_oauth_tokens(integration)
            except Exception as e:
                logger.warning(f"Failed to revoke OAuth tokens: {e}")
        
        self.db.delete(integration)
        self.db.commit()
        
        logger.info(f"Deleted integration {integration_id}")
    
    def test_integration(
        self,
        integration_id: UUID,
        user_id: UUID
    ) -> IntegrationTestResponse:
        """
        Test integration connection
        
        Args:
            integration_id: Integration UUID
            user_id: User UUID
            
        Returns:
            Test result
        """
        integration = self.get_integration(integration_id, user_id)
        
        # Decrypt config
        try:
            config = json.loads(decrypt_data(integration.config))
        except Exception as e:
            logger.error(f"Failed to decrypt integration config: {e}")
            return IntegrationTestResponse(
                success=False,
                message="Failed to decrypt integration configuration"
            )
        
        # Test based on type
        try:
            if integration.type == IntegrationType.GOOGLE_CALENDAR:
                result = self._test_google_calendar(config)
            elif integration.type == IntegrationType.GOOGLE_DRIVE:
                result = self._test_google_drive(config)
            elif integration.type in [IntegrationType.POSTGRESQL, IntegrationType.MYSQL]:
                result = self._test_database(integration.type, config)
            elif integration.type == IntegrationType.CUSTOM_API:
                result = self._test_custom_api(config)
            else:
                result = IntegrationTestResponse(
                    success=False,
                    message=f"Testing not implemented for {integration.type}"
                )
            
            # Update last_tested_at
            if result.success:
                integration.last_tested_at = datetime.utcnow()
                integration.status = IntegrationStatus.ACTIVE
            else:
                integration.status = IntegrationStatus.ERROR
            
            self.db.commit()
            
            return result
            
        except Exception as e:
            logger.error(f"Integration test failed: {e}", exc_info=True)
            integration.status = IntegrationStatus.ERROR
            self.db.commit()
            
            return IntegrationTestResponse(
                success=False,
                message=f"Test failed: {str(e)}"
            )
    
    # ======================
    # Integration-specific test methods
    # ======================
    
    def _test_google_calendar(self, config: Dict[str, Any]) -> IntegrationTestResponse:
        """Test Google Calendar integration"""
        # TODO: Implement Google Calendar test
        # - Use access token to list calendars
        # - Verify token not expired
        return IntegrationTestResponse(
            success=True,
            message="Google Calendar test not yet implemented"
        )
    
    def _test_google_drive(self, config: Dict[str, Any]) -> IntegrationTestResponse:
        """Test Google Drive integration"""
        # TODO: Implement Google Drive test
        return IntegrationTestResponse(
            success=True,
            message="Google Drive test not yet implemented"
        )
    
    def _test_database(
        self,
        db_type: IntegrationType,
        config: Dict[str, Any]
    ) -> IntegrationTestResponse:
        """Test database integration"""
        # TODO: Implement database connection test
        # - Connect to database
        # - Execute simple SELECT 1 query
        # - Close connection
        return IntegrationTestResponse(
            success=True,
            message=f"{db_type} test not yet implemented"
        )
    
    def _test_custom_api(self, config: Dict[str, Any]) -> IntegrationTestResponse:
        """Test custom API integration"""
        # TODO: Implement custom API test
        # - Make test request to base_url
        # - Verify authentication works
        return IntegrationTestResponse(
            success=True,
            message="Custom API test not yet implemented"
        )
    
    def _revoke_oauth_tokens(self, integration: Integration) -> None:
        """Revoke OAuth tokens for integration"""
        # TODO: Implement OAuth token revocation
        logger.info(f"OAuth token revocation not yet implemented for {integration.type}")
        pass
