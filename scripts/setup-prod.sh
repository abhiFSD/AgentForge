#!/bin/bash
# AgentForge Production Setup Script

set -e

DOMAIN="agentforge.com"
EMAIL="your-email@example.com"

echo "=== AgentForge Production Setup ==="

# Create directories
echo "Creating directories..."
mkdir -p nginx/ssl certbot/conf certbot/www

# Check if .env exists
if [ ! -f .env ]; then
    echo "ERROR: .env file not found!"
    echo "Copy .env.prod to .env and fill in the values"
    exit 1
fi

# Initial nginx config (no SSL for Let's Encrypt challenge)
echo "Creating initial nginx config for SSL challenge..."
cat > nginx/nginx-init.conf << 'EOF'
events { worker_connections 1024; }
http {
    server {
        listen 80;
        server_name agentforge.com www.agentforge.com;
        
        location /.well-known/acme-challenge/ {
            root /var/www/certbot;
        }
        
        location / {
            return 200 'AgentForge - Setting up SSL...';
            add_header Content-Type text/plain;
        }
    }
}
EOF

# Start nginx with init config
echo "Starting nginx for SSL challenge..."
docker run -d --name nginx-init \
    -p 80:80 \
    -v $(pwd)/nginx/nginx-init.conf:/etc/nginx/nginx.conf:ro \
    -v $(pwd)/certbot/www:/var/www/certbot:ro \
    nginx:alpine

# Wait for nginx to start
sleep 5

# Get SSL certificate
echo "Obtaining SSL certificate from Let's Encrypt..."
docker run --rm \
    -v $(pwd)/certbot/conf:/etc/letsencrypt \
    -v $(pwd)/certbot/www:/var/www/certbot \
    certbot/certbot certonly --webroot \
    --webroot-path=/var/www/certbot \
    --email $EMAIL \
    --agree-tos \
    --no-eff-email \
    -d $DOMAIN \
    -d www.$DOMAIN

# Stop init nginx
echo "Stopping init nginx..."
docker stop nginx-init && docker rm nginx-init

# Build and start all services
echo "Building and starting all services..."
docker-compose -f docker-compose.prod.yml up -d --build

echo ""
echo "=== Setup Complete ==="
echo "Your site should be available at https://$DOMAIN"
echo ""
echo "Useful commands:"
echo "  docker-compose -f docker-compose.prod.yml logs -f     # View logs"
echo "  docker-compose -f docker-compose.prod.yml ps          # View status"
echo "  docker-compose -f docker-compose.prod.yml restart     # Restart services"
