# AWS Full Stack Cloud Deployment — ShopSphere

A full-stack e-commerce application deployed on AWS, demonstrating multi-tier cloud networking, secure application delivery, managed database and caching, infrastructure monitoring, and centralized log analytics.

## Application Preview

![ShopSphere homepage](screenshots/homepage.png)

**Live application:** https://shop.shaikmisbahur.in

## Architecture

![ShopSphere AWS architecture](architecture/architecture.png)

The architecture uses an Amazon VPC with eight subnets across public, frontend, backend, and database tiers. User traffic reaches the application through Route 53, CloudFront, and an internet-facing Application Load Balancer. The frontend runs on Amazon EC2 with Nginx and calls the Flask backend through an internal Application Load Balancer. The backend uses Amazon RDS for MySQL data and Amazon ElastiCache for Redis caching.

## AWS Services Implemented

### Networking and compute
- **Amazon VPC** — isolated network boundary for the application.
- **Subnets** — separate public, frontend, backend, and database network tiers (eight subnets).
- **Internet Gateway and NAT Gateway** — internet connectivity for public resources and outbound access from private resources.
- **Route Tables and Security Groups** — route network traffic and control instance-level access.
- **Amazon EC2** — hosts the frontend and backend application tiers.
- **AWS Systems Manager Session Manager** — secure instance administration without SSH key-based access.

### Application delivery
- **Amazon Route 53** — DNS routing for the application domain.
- **Amazon CloudFront** — content delivery and HTTPS entry point for the application.
- **AWS Certificate Manager (ACM)** — TLS certificate used for HTTPS.
- **Application Load Balancer** — internet-facing frontend entry point and internal load balancer for backend traffic.

### Data and security
- **Amazon RDS for MySQL** — relational application database in private database subnets.
- **Amazon ElastiCache for Redis** — caches product data to reduce repeated database reads.
- **AWS Secrets Manager** — stores database credentials outside application source code.
- **AWS IAM roles and policies** — grants EC2 and AWS services the permissions they need.
- **Nginx, Flask, PM2, Python and Boto3** — frontend web serving, backend APIs, process management and AWS SDK integration.

### Monitoring and logging
- **Node Exporter** — exposes Linux host metrics from frontend and backend instances.
- **Prometheus** — scrapes and stores infrastructure metrics.
- **Grafana** — dashboards for infrastructure visibility.
- **Alertmanager** — handles Prometheus alert routing.
- **Amazon CloudWatch and CloudWatch Agent** — collects instance metrics and application log files.
- **AWS Lambda** — exports CloudWatch log data to Amazon S3.
- **Amazon S3** — stores exported compressed log files.
- **Amazon Athena** — queries exported backend log data using SQL.

## Request and observability flows

### Application request flow
1. A user accesses the ShopSphere domain.
2. Route 53 resolves the domain and CloudFront serves the application entry point.
3. The internet-facing Application Load Balancer routes traffic to the frontend EC2 instance.
4. Nginx serves the frontend and proxies application API requests through the internal load balancer.
5. The Flask backend reads and writes application data in RDS and uses Redis for product caching.

### Monitoring flow
Frontend and backend Node Exporter metrics are scraped by Prometheus and visualized in Grafana. Prometheus alert rules are handled by Alertmanager.

### Log analytics flow
CloudWatch Agent sends application logs to CloudWatch Logs. Lambda exports log data to S3, where the backend export is queried using Athena.

## Repository Structure

```text
.
├── README.md
├── screenshots/
│   └── homepage.png
├── architecture/
│   └── architecture.png
├── frontend/
├── backend/
├── database/
├── nginx/
├── monitoring/
├── cloudwatch/
└── lambda/
```

Application source and configuration directories will contain the project files, with secrets and environment-specific values excluded.

## Security Notes

- Database resources are placed in private subnets.
- Security Groups restrict communication between application tiers.
- Session Manager is used for administrative access to EC2.
- Database credentials are retrieved from Secrets Manager.
- HTTPS is configured with ACM certificates.
- Do not commit access keys, passwords, private keys, `.env` files, or sensitive Terraform state.

## Future Enhancements

The following are potential future improvements and are **not represented as implemented features**:
- AWS WAF for additional web application protection.
- Auto Scaling Group for automated EC2 scaling.
- PagerDuty integration for alert notifications.

## Author

**Shaik Misbahur Rahman**

Cloud & DevOps Enthusiast

- Portfolio: https://shaikmisbahur.in
- Application: https://shop.shaikmisbahur.in

---
Built as a hands-on AWS cloud deployment project.
