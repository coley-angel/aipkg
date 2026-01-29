# Kubernetes Operations Context

## Cluster Management

### Common kubectl Commands

```bash
# Get cluster info
kubectl cluster-info
kubectl get nodes

# Namespace operations
kubectl get namespaces
kubectl config set-context --current --namespace=<namespace>

# Resource management
kubectl get pods -A
kubectl describe pod <pod-name>
kubectl logs <pod-name> -f
```

## Deployment Patterns

### Rolling Update
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: app
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
```

## Troubleshooting

- Check pod status and events
- Review logs from all containers
- Verify resource limits and requests
- Check network policies and ingress rules
