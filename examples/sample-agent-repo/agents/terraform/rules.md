# Terraform Development Rules

## Code Style

- Use consistent naming conventions (snake_case for resources)
- Always include descriptions for resources
- Use variables for reusable values
- Organize code into logical modules

## Best Practices

- Always use remote state with locking
- Implement proper tagging strategy
- Use data sources instead of hardcoding values
- Version pin all providers and modules
- Use terraform fmt before committing
- Run terraform validate regularly

## Security

- Never commit credentials or secrets
- Use AWS Secrets Manager or similar for sensitive data
- Implement least privilege IAM policies
- Enable encryption at rest and in transit
- Use private subnets for resources when possible

## Documentation

- Document all variables with descriptions
- Include examples in module README
- Maintain CHANGELOG for module versions
- Document provider version requirements
