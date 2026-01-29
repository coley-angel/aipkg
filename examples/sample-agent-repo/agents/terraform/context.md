# Terraform Development Context

## Project Overview

This agent provides context and guidance for Terraform infrastructure as code development.

## Common Patterns

### Resource Naming
```hcl
resource "aws_s3_bucket" "example" {
  bucket = "${var.project_name}-${var.environment}-data"
  
  tags = {
    Name        = "${var.project_name}-${var.environment}-data"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}
```

### Module Structure
```
modules/
├── vpc/
│   ├── main.tf
│   ├── variables.tf
│   ├── outputs.tf
│   └── README.md
```

## Environment Management

- Use workspaces or separate state files per environment
- Implement environment-specific variable files
- Use consistent naming across environments
