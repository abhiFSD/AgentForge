# AgentForge - Deployment Checklist

**Version:** 1.0  
**Last Updated:** February 12, 2026  
**Purpose:** Step-by-step guide for safe production deployment

---

## Pre-Deployment Checklist

Complete ALL items before deploying to production.

### Code Quality

- [ ] All tests passing (`pytest` for backend, `npm test` for frontend)
- [ ] No TypeScript errors (`npm run type-check`)
- [ ] Code linted and formatted (`flake8`, `black`, `eslint`)
- [ ] No console.log or debug statements in production code
- [ ] All TODOs resolved or documented
- [ ] Code reviewed by at least one other developer

### Security

- [ ] Security audit passed (`python scripts/security_check.py`)
- [ ] No secrets in code (check with `git grep -i 'api_key\|secret\|password'`)
- [ ] Environment variables configured in AWS Secrets Manager
- [ ] HTTPS enforced (check `FRONTEND_URL` and `API_BASE_URL` use https://)
- [ ] DEBUG mode disabled (`DEBUG=false`)
- [ ] CORS configured with production domains only
- [ ] Rate limiting enabled and tested
- [ ] SQL injection prevention verified (using parameterized queries)
- [ ] XSS protection enabled (CSP headers, output sanitization)
- [ ] Authentication working (Clerk JWT validation)
- [ ] Encryption keys rotated if needed

### Performance

- [ ] Load tests passed (`python scripts/load_test.py`)
- [ ] API endpoints respond within SLA (P95 < 1s)
- [ ] Database queries optimized (check `EXPLAIN ANALYZE`)
- [ ] No N+1 query problems
- [ ] Proper indexes on all frequently queried columns
- [ ] Database connection pooling configured
- [ ] Celery workers running for background tasks
- [ ] File upload handling tested (large files)

### Database

- [ ] **Database backup created** (critical!)
- [ ] Migrations tested on staging
- [ ] No data loss in migrations (test rollback)
- [ ] Migration runs on production (`alembic upgrade head`)
- [ ] Database size acceptable (< 80% of allocated storage)
- [ ] Vacuum and analyze run recently

### Infrastructure

- [ ] All services running and healthy
  - [ ] PostgreSQL RDS
  - [ ] Qdrant Cloud
  - [ ] ElastiCache Redis
  - [ ] ECS tasks (backend, celery)
- [ ] CloudWatch alarms configured
- [ ] Log groups created
- [ ] Health check endpoint responding (`/health`)
- [ ] DNS configured correctly
- [ ] SSL certificates valid and not expiring soon
- [ ] CDN configured (CloudFront for S3 assets)

### Monitoring

- [ ] Sentry configured for error tracking
- [ ] CloudWatch metrics reporting correctly
- [ ] Alerts tested (send test alert)
- [ ] On-call rotation defined
- [ ] Incident response plan reviewed

### External Services

- [ ] Clerk production keys configured
- [ ] AWS Bedrock access verified
- [ ] S3 bucket configured with versioning
- [ ] Stripe production keys (if applicable)
- [ ] Third-party API limits checked

### Documentation

- [ ] CHANGELOG.md updated with new version
- [ ] API documentation up to date
- [ ] Deployment runbook reviewed
- [ ] Rollback procedure tested

---

## Deployment Steps

### 1. Pre-Deployment Notification

**Time:** T-24 hours

```bash
# Notify team via Slack/email
# Example message:
📢 Production Deployment Scheduled
Version: v1.2.0
Time: Feb 12, 2026 22:00 UTC
Duration: ~30 minutes
Impact: Brief API downtime during migration
```

### 2. Create Database Backup

**Time:** T-1 hour

```bash
# Create backup
aws rds create-db-snapshot \
  --db-instance-identifier agentforge-prod \
  --db-snapshot-identifier agentforge-prod-pre-deploy-$(date +%Y%m%d-%H%M)

# Verify backup
aws rds describe-db-snapshots \
  --db-instance-identifier agentforge-prod \
  --query 'DBSnapshots[0].[DBSnapshotIdentifier,Status]'

# Wait for "available" status
```

### 3. Enable Maintenance Mode (Optional)

**Time:** T-15 minutes

```bash
# Set environment variable to show maintenance page
aws secretsmanager update-secret \
  --secret-id agentforge/prod/maintenance_mode \
  --secret-string '{"enabled": true}'

# Frontend will show maintenance page if enabled
```

### 4. Backend Deployment

**Time:** T-0

#### 4.1. Build and Push Docker Image

```bash
cd backend

# Get git commit hash
GIT_HASH=$(git rev-parse --short HEAD)
IMAGE_TAG="v1.2.0-${GIT_HASH}"

# Build image
docker build -t agentforge-backend:${IMAGE_TAG} .

# Login to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin \
  123456789.dkr.ecr.us-east-1.amazonaws.com

# Tag and push
ECR_REPO="123456789.dkr.ecr.us-east-1.amazonaws.com/agentforge-backend"
docker tag agentforge-backend:${IMAGE_TAG} ${ECR_REPO}:${IMAGE_TAG}
docker tag agentforge-backend:${IMAGE_TAG} ${ECR_REPO}:latest
docker push ${ECR_REPO}:${IMAGE_TAG}
docker push ${ECR_REPO}:latest

echo "Image pushed: ${ECR_REPO}:${IMAGE_TAG}"
```

#### 4.2. Update ECS Task Definition

```bash
# Register new task definition
TASK_DEF_ARN=$(aws ecs register-task-definition \
  --cli-input-json file://deploy/ecs-task-definition-prod.json \
  --query 'taskDefinition.taskDefinitionArn' \
  --output text)

echo "Task definition registered: ${TASK_DEF_ARN}"
```

#### 4.3. Run Database Migrations

```bash
# Run migrations as one-off task
MIGRATION_TASK=$(aws ecs run-task \
  --cluster agentforge-prod \
  --task-definition agentforge-backend-prod \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx]}" \
  --overrides '{"containerOverrides":[{"name":"backend","command":["alembic","upgrade","head"]}]}' \
  --query 'tasks[0].taskArn' \
  --output text)

echo "Migration task started: ${MIGRATION_TASK}"

# Wait for completion
echo "Waiting for migrations to complete..."
aws ecs wait tasks-stopped --cluster agentforge-prod --tasks ${MIGRATION_TASK}

# Check exit code
EXIT_CODE=$(aws ecs describe-tasks \
  --cluster agentforge-prod \
  --tasks ${MIGRATION_TASK} \
  --query 'tasks[0].containers[0].exitCode' \
  --output text)

if [ "$EXIT_CODE" != "0" ]; then
    echo "❌ Migrations failed! Exit code: ${EXIT_CODE}"
    echo "Check logs:"
    echo "aws logs tail /ecs/agentforge-backend-prod --follow"
    exit 1
fi

echo "✅ Migrations completed successfully"
```

#### 4.4. Update ECS Service

```bash
# Update service with new task definition
aws ecs update-service \
  --cluster agentforge-prod \
  --service agentforge-backend \
  --task-definition ${TASK_DEF_ARN} \
  --force-new-deployment

echo "ECS service update initiated"

# Wait for service to stabilize
echo "Waiting for service to stabilize (this may take 5-10 minutes)..."
aws ecs wait services-stable \
  --cluster agentforge-prod \
  --services agentforge-backend

echo "✅ Backend deployment complete"
```

### 5. Frontend Deployment

**Time:** T+10 minutes (or concurrent with backend)

#### 5.1. Deploy to Vercel

```bash
cd frontend

# Deploy to production
vercel --prod

# Or via GitHub (push to main branch)
git push origin main

# Wait for deployment
# Check: https://vercel.com/your-team/agentforge-frontend/deployments
```

#### 5.2. Verify Deployment

```bash
# Check frontend is live
curl -I https://agentforge.com

# Check API is accessible from frontend
curl https://agentforge.com/api/health
```

### 6. Post-Deployment Verification

**Time:** T+15 minutes

#### 6.1. Health Checks

```bash
# Backend health
curl https://api.agentforge.com/health

# Expected response:
# {
#   "status": "healthy",
#   "version": "1.2.0",
#   "services": {
#     "database": "healthy",
#     "qdrant": "healthy",
#     "redis": "healthy"
#   }
# }

# Frontend health
curl -I https://agentforge.com
# Should return 200 OK
```

#### 6.2. Smoke Tests

Run these manual tests:

- [ ] **Authentication**
  - [ ] Sign up new user
  - [ ] Log in existing user
  - [ ] Log out
  
- [ ] **Core Features**
  - [ ] Create workspace
  - [ ] Create folder
  - [ ] Upload file (small)
  - [ ] Create agent
  - [ ] Send chat message
  - [ ] Receive streaming response
  
- [ ] **API Endpoints**
  - [ ] List workspaces: `GET /api/v1/workspaces`
  - [ ] List agents: `GET /api/v1/workspaces/{id}/agents`
  - [ ] Chat: `POST /api/v1/sessions/{id}/messages`

#### 6.3. Monitor Logs

```bash
# Watch CloudWatch logs for errors
aws logs tail /ecs/agentforge-backend-prod --follow --filter-pattern "ERROR"

# Check Sentry for new errors
# https://sentry.io/organizations/your-org/issues/

# Check CloudWatch metrics
# - Error rate
# - Response time
# - Request count
```

### 7. Disable Maintenance Mode

**Time:** T+20 minutes (after verification)

```bash
# Disable maintenance mode
aws secretsmanager update-secret \
  --secret-id agentforge/prod/maintenance_mode \
  --secret-string '{"enabled": false}'

echo "✅ Maintenance mode disabled - site fully operational"
```

### 8. Post-Deployment Notification

```bash
# Notify team via Slack/email
# Example message:
✅ Production Deployment Complete
Version: v1.2.0
Status: SUCCESS
All smoke tests passed
Monitoring: https://console.aws.amazon.com/cloudwatch
```

---

## Rollback Procedure

If deployment fails or critical issues discovered:

### Immediate Rollback (< 15 minutes)

```bash
# 1. Get previous task definition
PREVIOUS_TASK_DEF=$(aws ecs describe-services \
  --cluster agentforge-prod \
  --services agentforge-backend \
  --query 'services[0].deployments[1].taskDefinition' \
  --output text)

echo "Rolling back to: ${PREVIOUS_TASK_DEF}"

# 2. Update service to previous version
aws ecs update-service \
  --cluster agentforge-prod \
  --service agentforge-backend \
  --task-definition ${PREVIOUS_TASK_DEF}

# 3. Wait for rollback
aws ecs wait services-stable \
  --cluster agentforge-prod \
  --services agentforge-backend

echo "✅ Rollback complete"

# 4. Rollback database (if needed)
# Only if new migration caused issues
alembic downgrade -1

# Or restore from backup
aws rds restore-db-instance-from-db-snapshot \
  --db-instance-identifier agentforge-prod-rollback \
  --db-snapshot-identifier agentforge-prod-pre-deploy-20260212-2200

# 5. Rollback frontend (Vercel)
# Go to Vercel dashboard → Deployments → Previous deployment → Promote to Production
# Or via CLI:
vercel rollback

# 6. Notify team
echo "🔴 ROLLBACK EXECUTED - investigating issue"
```

### Database Rollback

```bash
# Option 1: Rollback migration
alembic downgrade -1

# Option 2: Restore from snapshot (if migration corrupted data)
# NOTE: This will cause downtime!

# 1. Rename current instance
aws rds modify-db-instance \
  --db-instance-identifier agentforge-prod \
  --new-db-instance-identifier agentforge-prod-broken \
  --apply-immediately

# 2. Restore from snapshot
aws rds restore-db-instance-from-db-snapshot \
  --db-instance-identifier agentforge-prod \
  --db-snapshot-identifier agentforge-prod-pre-deploy-20260212-2200

# 3. Wait for restoration (~10-30 minutes)
aws rds wait db-instance-available \
  --db-instance-identifier agentforge-prod

# 4. Update connection string if needed
# 5. Restart ECS tasks
aws ecs update-service \
  --cluster agentforge-prod \
  --service agentforge-backend \
  --force-new-deployment
```

---

## Monitoring Post-Deployment

### First 24 Hours

Monitor these metrics closely:

1. **Error Rate** (CloudWatch/Sentry)
   - Target: < 0.1% error rate
   - Alert if > 1%

2. **Response Time** (CloudWatch)
   - Target: P95 < 1s
   - Alert if P95 > 2s

3. **Request Volume** (CloudWatch)
   - Compare to previous week
   - Alert if drops > 50%

4. **Database Performance**
   - CPU < 70%
   - Connections < 80% of max
   - Query latency < 100ms

5. **User Feedback**
   - Monitor support channels
   - Check social media mentions
   - Review Sentry user feedback

### Weekly Review

- [ ] Review all deployment metrics
- [ ] Check for new Sentry issues
- [ ] Review database growth
- [ ] Check AWS costs
- [ ] Update runbook with lessons learned

---

## Emergency Contacts

| Role | Name | Contact |
|------|------|---------|
| Tech Lead | [Name] | [Phone/Slack] |
| DevOps | [Name] | [Phone/Slack] |
| On-Call Engineer | [Rotation] | [PagerDuty] |
| AWS Support | - | support.console.aws.amazon.com |

---

## Common Issues & Solutions

### Issue: Migration Failed

**Symptoms:** Migration task exits with non-zero code

**Solution:**
1. Check logs: `aws logs tail /ecs/agentforge-backend-prod --follow`
2. Identify failing migration
3. Fix migration file
4. Rollback: `alembic downgrade -1`
5. Re-run corrected migration

### Issue: High Error Rate After Deployment

**Symptoms:** Sentry showing spike in errors

**Solution:**
1. Check error types in Sentry
2. If all same error → likely code issue → rollback
3. If mixed errors → check infrastructure (DB, Redis, Qdrant)
4. Roll back if > 5% error rate

### Issue: Slow Response Times

**Symptoms:** CloudWatch shows P95 > 2s

**Solution:**
1. Check database connections
2. Check Redis connectivity
3. Check Qdrant response time
4. Scale up ECS tasks if CPU > 80%
5. Consider rolling back if performance critical

### Issue: Database Connection Pool Exhausted

**Symptoms:** "Too many connections" errors

**Solution:**
```bash
# Temporarily increase pool size
aws rds modify-db-instance \
  --db-instance-identifier agentforge-prod \
  --max-connections 200 \
  --apply-immediately

# Or restart ECS tasks to reset connections
aws ecs update-service \
  --cluster agentforge-prod \
  --service agentforge-backend \
  --force-new-deployment
```

---

## Deployment History

| Version | Date | Deployed By | Notes | Rollback? |
|---------|------|-------------|-------|-----------|
| v1.2.0 | 2026-02-12 | [Name] | Added agent templates | No |
| v1.1.0 | 2026-02-05 | [Name] | File upload fixes | No |
| v1.0.1 | 2026-01-28 | [Name] | Hotfix: Auth bug | No |
| v1.0.0 | 2026-01-20 | [Name] | Initial launch | No |

---

**Last Reviewed:** February 12, 2026  
**Next Review:** March 12, 2026  
**Owner:** DevOps Team
