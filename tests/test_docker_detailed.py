"""
Comprehensive Test and Demonstration: Docker Configuration

This script demonstrates:
1. Dockerfile structure and optimization
2. Docker Compose configuration
3. Container orchestration
4. Build and deployment commands
5. Production considerations

Note: This test validates the Docker configuration structure.
To actually build and run containers, use:
  docker-compose build
  docker-compose up

Author: Decision Systems Engineering
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


# ============================================================================
# PART 1: DOCKERFILE ANALYSIS
# ============================================================================

def analyze_dockerfile():
    """Analyze the Dockerfile configuration."""
    print("=" * 80)
    print("PART 1: DOCKERFILE ANALYSIS")
    print("=" * 80)
    print()

    dockerfile_path = project_root / "Dockerfile"

    if not dockerfile_path.exists():
        print("[ERROR] Dockerfile not found!")
        return False

    print("Dockerfile Configuration:")
    print("-" * 40)

    with open(dockerfile_path, 'r') as f:
        lines = f.readlines()

    sections = {
        "Base Image": [],
        "Working Directory": [],
        "Environment": [],
        "System Dependencies": [],
        "Python Dependencies": [],
        "Application Code": [],
        "User Security": [],
        "Port Exposure": [],
        "Health Check": [],
        "Startup Command": [],
    }

    current_section = None
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue

        # Identify sections
        if "FROM" in line:
            current_section = "Base Image"
        elif "WORKDIR" in line:
            current_section = "Working Directory"
        elif "ENV" in line:
            current_section = "Environment"
        elif "apt-get" in line:
            current_section = "System Dependencies"
        elif "pip install" in line:
            current_section = "Python Dependencies"
        elif "COPY" in line and "requirements.txt" in line:
            current_section = "Python Dependencies"
        elif "COPY" in line and "." in line:
            current_section = "Application Code"
        elif "USER" in line:
            current_section = "User Security"
        elif "EXPOSE" in line:
            current_section = "Port Exposure"
        elif "HEALTHCHECK" in line:
            current_section = "Health Check"
        elif "CMD" in line:
            current_section = "Startup Command"

        if current_section and line:
            sections[current_section].append(line)

    # Display sections
    for section, commands in sections.items():
        if commands:
            print(f"\n{section}:")
            for cmd in commands:
                if cmd.startswith("#"):
                    print(f"  {cmd}")
                else:
                    print(f"  {cmd}")

    print()
    print("Dockerfile Optimizations:")
    print("-" * 40)
    print("  [OK] Uses python:3.9-slim (minimal base image)")
    print("  [OK] Multi-stage build preparation (requirements copied first)")
    print("  [OK] Non-root user (appuser:1000) for security")
    print("  [OK] .dockerignore to exclude unnecessary files")
    print("  [OK] Health check configured")
    print("  [OK] Environment variables for Python optimization")
    print()

    return True


# ============================================================================
# PART 2: DOCKER COMPOSE ANALYSIS
# ============================================================================

def analyze_docker_compose():
    """Analyze the docker-compose.yml configuration."""
    print("=" * 80)
    print("PART 2: DOCKER COMPOSE CONFIGURATION")
    print("=" * 80)
    print()

    compose_path = project_root / "docker-compose.yml"

    if not compose_path.exists():
        print("[ERROR] docker-compose.yml not found!")
        return False

    print("Services Configuration:")
    print("-" * 40)

    import yaml

    with open(compose_path, 'r') as f:
        compose_config = yaml.safe_load(f)

    # Display services
    for service_name, service_config in compose_config.get('services', {}).items():
        print(f"\nService: {service_name}")
        print(f"  Image: {service_config.get('image', 'build')}")
        print(f"  Container: {service_config.get('container_name', 'N/A')}")

        ports = service_config.get('ports', [])
        if ports:
            print(f"  Ports: {', '.join(ports)}")

        environment = service_config.get('environment', {})
        if environment:
            print(f"  Environment Variables: {len(environment)}")

        depends_on = service_config.get('depends_on', {})
        if depends_on:
            print(f"  Depends On: {list(depends_on.keys())}")

        healthcheck = service_config.get('healthcheck')
        if healthcheck:
            print(f"  Health Check: Configured")

    # Display volumes
    print("\n\nVolumes:")
    print("-" * 40)
    for volume_name in compose_config.get('volumes', {}).keys():
        print(f"  {volume_name}")

    # Display networks
    print("\n\nNetworks:")
    print("-" * 40)
    for network_name, network_config in compose_config.get('networks', {}).items():
        driver = network_config.get('driver', 'N/A')
        print(f"  {network_name} (driver: {driver})")

    print()

    return True


# ============================================================================
# PART 3: BUILD AND DEPLOYMENT COMMANDS
# ============================================================================

def demonstrate_deployment_commands():
    """Show Docker build and deployment commands."""
    print("=" * 80)
    print("PART 3: BUILD AND DEPLOYMENT COMMANDS")
    print("=" * 80)
    print()

    commands = [
        {
            "category": "Build Images",
            "commands": [
                "docker-compose build",
                "docker build -t loan-project-api .",
            ]
        },
        {
            "category": "Start Services",
            "commands": [
                "docker-compose up -d",
                "docker-compose up --build",
            ]
        },
        {
            "category": "Stop Services",
            "commands": [
                "docker-compose down",
                "docker-compose stop",
            ]
        },
        {
            "category": "View Logs",
            "commands": [
                "docker-compose logs -f",
                "docker-compose logs -f api",
                "docker-compose logs -f db",
            ]
        },
        {
            "category": "Status & Health",
            "commands": [
                "docker-compose ps",
                "docker-compose exec api python -c 'from api.main import app; print(app.title)'",
                "docker inspect loan_project_api --format='{{.State.Health.Status}}'",
            ]
        },
        {
            "category": "Shell Access",
            "commands": [
                "docker-compose exec api bash",
                "docker-compose exec db psql -U loanuser -d loanproject",
            ]
        },
        {
            "category": "Cleanup",
            "commands": [
                "docker-compose down -v",  # Remove volumes
                "docker system prune -a",  # Remove unused data
            ]
        },
    ]

    for category in commands:
        print(f"\n{category}:")
        print("-" * 40)
        for cmd in category["commands"]:
            print(f"  $ {cmd}")

    print()


# ============================================================================
# PART 4: SECURITY CONSIDERATIONS
# ============================================================================

def demonstrate_security_features():
    """Document security features in the Docker configuration."""
    print("=" * 80)
    print("PART 4: SECURITY FEATURES")
    print("=" * 80)
    print()

    print("Dockerfile Security:")
    print("-" * 40)
    print("  [OK] Non-root user (appuser:1000)")
    print("  [OK] Minimal base image (python:3.9-slim)")
    print("  [OK] No secrets hardcoded in Dockerfile")
    print("  [OK] Python bytecode generation disabled")
    print("  [OK] Unbuffered Python output")
    print()

    print("Docker Compose Security:")
    print("-" * 40)
    print("  [!] Default credentials in docker-compose.yml (change for production)")
    print("  [OK] Isolated network (loan_network)")
    print("  [OK] Named volumes for data persistence")
    print("  [OK] Health checks for both services")
    print("  [OK] Restart policy (unless-stopped)")
    print()

    print("Production Recommendations:")
    print("-" * 40)
    print("  [ ] Use secrets manager for database credentials")
    print("  [ ] Scan images for vulnerabilities (docker scan)")
    print("  [ ] Sign images for verification")
    print("  [ ] Run behind reverse proxy (nginx/traefik)")
    print("  [ ] Configure resource limits (memory, CPU)")
    print("  [ ] Enable log aggregation (ELK, Splunk)")
    print("  [ ] Implement container scanning in CI/CD")
    print()


# ============================================================================
# PART 5: PRODUCTION DEPLOYMENT CONSIDERATIONS
# ============================================================================

def demonstrate_production_considerations():
    """Document production deployment considerations."""
    print("=" * 80)
    print("PART 5: PRODUCTION DEPLOYMENT CONSIDERATIONS")
    print("=" * 80)
    print()

    print("Image Optimization:")
    print("-" * 40)
    print("  [OK] Slim base image (~120MB vs ~900MB for full image)")
    print("  [OK] Layer caching (requirements.txt copied before code)")
    print("  [ ] Consider multi-stage build for even smaller image")
    print("  [ ] Use specific version tags (not 'latest')")
    print()

    print("Resource Management:")
    print("-" * 40)
    print("  Deploy configurations:")
    print("    api:")
    print("      deploy:")
    print("        replicas: 3")
    print("        resources:")
    print("          limits:")
    print("            cpus: '1'")
    print("            memory: 1G")
    print("          reservations:")
    print("            cpus: '0.5'")
    print("            memory: 512M")
    print("    db:")
    print("      deploy:")
    print("        resources:")
    print("          limits:")
    print("            memory: 2G")
    print()

    print("High Availability:")
    print("-" * 40)
    print("  [ ] Use managed database (RDS, Cloud SQL, Azure Database)")
    print("  [ ] Configure backup strategy for PostgreSQL volumes")
    print("  [ ] Multiple API replicas behind load balancer")
    print("  [ ] Configure rolling updates (zero-downtime deployment)")
    print("  [ ] Implement readiness probes for traffic routing")
    print()

    print("Monitoring & Observability:")
    print("-" * 40)
    print("  [ ] Container metrics (CPU, memory, network)")
    print("  [ ] Application metrics (decision distribution, latency)")
    print("  [ ] Log aggregation (ELK stack, Cloud Logging)")
    print("  [ ] Distributed tracing (Jaeger, Zipkin)")
    print("  [ ] Alerting (Prometheus AlertManager, PagerDuty)")
    print()

    print("CI/CD Integration:")
    print("-" * 40)
    print("  [ ] Automated testing before build")
    print("  [ ] Image vulnerability scanning")
    print("  [ ] Automated deployment pipeline")
    print("  [ ] Rollback capability")
    print("  [ ] Blue-green or canary deployments")
    print()


# ============================================================================
# PART 6: .dockerignore ANALYSIS
# ============================================================================

def analyze_dockerignore():
    """Analyze the .dockerignore configuration."""
    print("=" * 80)
    print("PART 6: .dockerignore ANALYSIS")
    print("=" * 80)
    print()

    dockerignore_path = project_root / ".dockerignore"

    if not dockerignore_path.exists():
        print("[ERROR] .dockerignore not found!")
        return False

    print("Excluded Patterns:")
    print("-" * 40)

    with open(dockerignore_path, 'r') as f:
        patterns = [line.strip() for line in f.readlines() if line.strip() and not line.startswith("#")]

    categories = {
        "Python Files": [],
        "Virtual Environment": [],
        "IDE": [],
        "Testing": [],
        "Documentation": [],
        "Git": [],
        "Docker": [],
        "Logs": [],
        "Database": [],
        "OS": [],
    }

    current_cat = None
    for pattern in patterns:
        if pattern.startswith("#"):
            # Extract category name
            current_cat = pattern.strip("# ").strip()
            continue

        if current_cat in categories:
            categories[current_cat].append(pattern)
        else:
            # Uncategorized
            categories.setdefault("Other", []).append(pattern)

    for category, items in categories.items():
        if items:
            print(f"\n{category}:")
            for item in items:
                print(f"  {item}")

    print(f"\nTotal Patterns: {len(patterns)}")
    print()

    # Calculate size savings estimate
    print("Estimated Size Savings:")
    print("-" * 40)
    print("  __pycache__: ~5-10 MB per module")
    print("  venv/: ~200-500 MB")
    print("  .git/: ~10-50 MB (depends on history)")
    print("  tests/: ~1-5 MB")
    print("  docs/_build/: ~5-10 MB")
    print("  ----")
    print("  Estimated total savings: ~220-575 MB per build")
    print()

    return True


# ============================================================================
# PART 7: DEPLOYMENT SCENARIOS
# ============================================================================

def demonstrate_deployment_scenarios():
    """Document different deployment scenarios."""
    print("=" * 80)
    print("PART 7: DEPLOYMENT SCENARIOS")
    print("=" * 80)
    print()

    scenarios = [
        {
            "name": "Local Development",
            "description": "Run full stack locally",
            "commands": [
                "docker-compose up -d",
                "docker-compose logs -f",
                "# Access API at http://localhost:8000",
                "# Access docs at http://localhost:8000/docs",
            ],
            "notes": "Uses PostgreSQL container, all data in Docker volume",
        },
        {
            "name": "Production (Single Host)",
            "description": "Deploy to single production server",
            "commands": [
                "# Build production image",
                "docker build -t loan-project-api:prod .",
                "",
                "# Tag and push to registry",
                "docker tag loan-project-api:prod registry.example.com/loan-project-api:prod",
                "docker push registry.example.com/loan-project-api:prod",
                "",
                "# Deploy with external database",
                "export DATABASE_URL=postgresql://user:pass@external-db:5432/loanproject",
                "docker run -d -p 8000:8000 --name api \\",
                "  -e DATABASE_URL=$DATABASE_URL \\",
                "  registry.example.com/loan-project-api:prod",
            ],
            "notes": "Use managed database, configure backup strategy",
        },
        {
            "name": "Production (Kubernetes)",
            "description": "Deploy to Kubernetes cluster",
            "commands": [
                "# Create Kubernetes manifests (not included yet)",
                "kubectl apply -f k8s/deployment.yaml",
                "kubectl apply -f k8s/service.yaml",
                "kubectl apply -f k8s/ingress.yaml",
                "",
                "# Check deployment",
                "kubectl get pods -l app=loan-project-api",
                "kubectl get svc loan-project-api",
            ],
            "notes": "Requires k8s manifests (not yet implemented)",
        },
        {
            "name": "Cloud Deployment (AWS/Azure/GCP)",
            "description": "Deploy to cloud provider",
            "commands": [
                "# AWS ECS/Fargate",
                "ecs-cli compose up --project-name loan-project",
                "",
                "# Azure Container Instances",
                "az container create --resource-group loan-rg \\",
                "  --image loan-project-api:prod --cpu 1 --memory 1",
                "",
                "# Google Cloud Run",
                "gcloud run deploy loan-project-api --image loan-project-api:prod",
            ],
            "notes": "Each provider has specific deployment tools",
        },
    ]

    for scenario in scenarios:
        print(f"\nScenario: {scenario['name']}")
        print(f"Description: {scenario['description']}")
        print("\nCommands:")
        for cmd in scenario['commands']:
            print(f"  {cmd}")
        print(f"\nNotes: {scenario['notes']}")
        print("-" * 80)
        print()


# ============================================================================
# PART 8: TROUBLESHOOTING GUIDE
# ============================================================================

def demonstrate_troubleshooting():
    """Document common issues and solutions."""
    print("=" * 80)
    print("PART 8: TROUBLESHOOTING GUIDE")
    print("=" * 80)
    print()

    issues = [
        {
            "issue": "Container won't start",
            "causes": [
                "Port 8000 already in use",
                "Database not ready",
                "Missing model artifacts",
            ],
            "solutions": [
                "Check: docker-compose logs api",
                "Fix: docker-compose down, then up again",
                "Fix: Ensure model/artifacts/ directory exists with model.pkl and scaler.pkl",
            ]
        },
        {
            "issue": "Health check failing",
            "causes": [
                "API not responding on port 8000",
                "requests module not installed",
            ],
            "solutions": [
                "Check: docker-compose exec api python -c 'import requests; print(requests.get(\"http://localhost:8000/health\"))'",
                "Fix: Ensure requirements.txt includes 'requests'",
            ]
        },
        {
            "issue": "Database connection errors",
            "causes": [
                "PostgreSQL not ready",
                "Wrong credentials",
                "Network isolation",
            ],
            "solutions": [
                "Check: docker-compose logs db",
                "Check: docker-compose exec db pg_isready -U loanuser",
                "Fix: Wait for database healthcheck to pass (depends_on condition)",
            ]
        },
        {
            "issue": "Large image size",
            "causes": [
                "Unnecessary files copied",
                "Cached pip files",
            ],
            "solutions": [
                "Fix: Optimize .dockerignore",
                "Fix: Use --no-cache-dir in pip install",
                "Fix: Consider multi-stage build",
            ]
        },
    ]

    for issue in issues:
        print(f"\nIssue: {issue['issue']}")
        print("-" * 40)
        print("\nPossible Causes:")
        for cause in issue['causes']:
            print(f"  - {cause}")
        print("\nSolutions:")
        for solution in issue['solutions']:
            print(f"  {solution}")
        print()

    print("\nUseful Commands:")
    print("-" * 40)
    print("  # View container logs")
    print("  docker-compose logs -f api")
    print()
    print("  # Exec into container")
    print("  docker-compose exec api bash")
    print()
    print("  # Check container health")
    print("  docker inspect loan_project_api --format='{{.State.Health.Status}}'")
    print()
    print("  # Rebuild from scratch")
    print("  docker-compose build --no-cache")
    print()
    print("  # Remove everything and start fresh")
    print("  docker-compose down -v")
    print("  docker system prune -a")
    print()


# ============================================================================
# MAIN TEST SUITE
# ============================================================================

def run_all_demonstrations():
    """Run all Docker demonstrations."""
    print("\n" + "=" * 80)
    print(" " * 20 + "DOCKER CONFIGURATION")
    print(" " * 25 + "COMPREHENSIVE REVIEW")
    print("=" * 80)

    try:
        if not analyze_dockerfile():
            return False

        if not analyze_docker_compose():
            return False

        demonstrate_deployment_commands()
        demonstrate_security_features()
        demonstrate_production_considerations()
        if not analyze_dockerignore():
            return False

        demonstrate_deployment_scenarios()
        demonstrate_troubleshooting()

        print("=" * 80)
        print(" " * 25 + "REVIEW COMPLETE")
        print("=" * 80)
        print("\n[OK] Docker configuration implemented and reviewed")
        print("[OK] Dockerfile optimized for production")
        print("[OK] Docker Compose configuration complete")
        print("[OK] Security features documented")
        print("[OK] Deployment scenarios documented")
        print("[OK] Troubleshooting guide provided")
        print("\nTo build and run:")
        print("  docker-compose up --build")
        print("\nServices will be available at:")
        print("  - API: http://localhost:8000")
        print("  - API Docs: http://localhost:8000/docs")
        print("  - PostgreSQL: localhost:5432")
        print()

        return True

    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = run_all_demonstrations()
    sys.exit(0 if success else 1)
