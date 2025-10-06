# Monit Generator

A simple tool for generating Monit configuration files from YAML using default templates.

## Features

- **Default templates**: Pre-configured templates for common monitoring scenarios
- **Simple YAML configuration**: Easy-to-write configuration format
- **Multiple monitoring types**: Website, process, network, filesystem, and service monitoring
- **Out-of-the-box services**: Ready-to-use templates for common services (nginx, apache, mysql, etc.)

## Installation

1. Clone the repository
2. Create and activate virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### List Available Templates
```bash
python monit_generator.py --list-templates
```

### Generate Configuration
```bash
python monit_generator.py config.yaml
python monit_generator.py config.yaml --link  # Also create symlink to /etc/monit/conf-enabled/
```

## Configuration Format

Create a YAML file with a `checks` section:

```yaml
checks:
  # Website monitoring - simple list of domains
  website:
    - example.com
    - api.example.com

  # Process monitoring - list with match and name
  process:
    - match: /usr/bin/myapp
      name: myapp
    - match: /opt/service/main
      name: service

  # Network interface monitoring - simple list of interfaces
  network:
    - eth0
    - wlan0

  # Filesystem monitoring - list with name and path
  filesystem:
    - name: root
      path: /
    - name: var
      path: /var

  # System monitoring - optional hostname
  system:
    hostname: myserver

  # Out-of-the-box service templates (no parameters needed)
  nginx: true
  apache: true
  mysql: true
  postgresql: true
  redis: true
  ssh: true
```

## Available Templates

### Parameterized Templates
- **website**: HTTPS monitoring with certificate validation
- **process**: Process existence and resource monitoring
- **network**: Network interface link and saturation monitoring
- **filesystem**: Disk space and inode monitoring
- **system**: System load and memory monitoring

### Out-of-the-Box Service Templates
- **nginx**: Nginx process monitoring
- **apache**: Apache process monitoring
- **mysql**: MySQL process monitoring
- **postgresql**: PostgreSQL process monitoring
- **redis**: Redis process monitoring
- **ssh**: SSH daemon monitoring

## Examples

### Simple Configuration
```yaml
checks:
  website:
    - example.com
  network:
    - eth0
  filesystem:
    - name: root
      path: /
  nginx: true
```

### Full Configuration
```yaml
checks:
  website:
    - api.example.com
    - www.example.com
  process:
    - match: /usr/sbin/nginx
      name: nginx
  network:
    - eth0
    - wlan0
  filesystem:
    - name: root
      path: /
  system:
    hostname: production-server
  nginx: true
  mysql: true
  redis: true
```

## Project Structure

```
monit-generator/
├── monit_generator.py         # Main generator script
├── templates/                 # Default Jinja2 templates
│   ├── website.monit.j2     # Website monitoring template
│   ├── process.monit.j2     # Process monitoring template
│   ├── network.monit.j2     # Network monitoring template
│   ├── filesystem.monit.j2  # Filesystem monitoring template
│   ├── system.monit.j2      # System monitoring template
│   ├── nginx.monit.j2       # Nginx service template
│   ├── apache.monit.j2      # Apache service template
│   ├── mysql.monit.j2       # MySQL service template
│   ├── postgresql.monit.j2  # PostgreSQL service template
│   ├── redis.monit.j2       # Redis service template
│   └── ssh.monit.j2         # SSH service template
├── generated/                # Generated monit configurations
├── config.yaml              # Example configuration
├── example-simple.yaml      # Simple example
├── example-full.yaml        # Full example
└── requirements.txt         # Python dependencies
```

## Template Customization

Templates are standard Jinja2 files in the `templates/` directory. You can modify them to suit your needs or create new ones.

## License

MIT License
