# Kubernetes Best Practices

## Resource Management

- Always set resource requests and limits
- Use namespaces to organize resources
- Implement resource quotas per namespace
- Use labels and selectors consistently

## Security

- Use RBAC for access control
- Implement network policies
- Scan images for vulnerabilities
- Use secrets for sensitive data
- Enable pod security policies

## High Availability

- Run multiple replicas for critical services
- Use pod disruption budgets
- Implement health checks (liveness/readiness probes)
- Distribute pods across availability zones

## Monitoring

- Implement centralized logging
- Use Prometheus for metrics
- Set up alerting for critical issues
- Monitor resource utilization
