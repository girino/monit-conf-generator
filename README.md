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
4. Set up environment variables (optional):
   ```bash
   cp env.example .env
   # Edit .env with your actual values
   ```

## Usage

### Environment Variables

The generator supports environment variables in templates using `$VARIABLE` or `${VARIABLE}` syntax. Variables can be provided in two ways:

1. **Using a .env file** (recommended):
   ```bash
   # Copy the example file
   cp env.example .env
   # Edit .env with your values
   ```

2. **Using system environment variables**:
   ```bash
   export SMTPHOST=smtp.example.com
   export SMTPPASS=your_password
   python monit_generator.py config.yaml
   ```

### List Available Templates
```bash
python monit_generator.py --list-templates
```

### Generate Configuration
```bash
python monit_generator.py config.yaml
python monit_generator.py config.yaml --link  # Also create symlink to /etc/monit/conf-enabled/
```

**Output Structure:**
Each configuration generates files in its own folder:
```
generated/
├── production-config/
│   ├── production-config.monit
│   └── bin/
│       └── check_updates.sh
└── test-config/
    ├── test-config.monit
    └── bin/
        └── check_updates.sh
```

- **Config folder**: Named after the YAML file (without extension)
- **Monit file**: `{config-name}.monit` inside the config folder
- **Scripts**: `bin/` directory with executable scripts (if system-updates is enabled)
- **Clean generation**: Existing folders are removed and recreated for clean output

## Configuration Format

Create a YAML file with optional `default` and `checks` sections. The `default` section contains global monit settings, while `checks` defines monitoring targets.

### Default Configuration

The `default` section contains global monit settings:

```yaml
default:
  daemon_interval: 30                    # Check interval in seconds (default: 30)
  mail_format: {}                       # Email format settings (subject is fixed)
  mailserver:                           # SMTP server settings
    host: "$SMTPHOST"
    port: "$SMTPPORT"
    from: "$SMTPFROM"                   # From email address
    username: "$SMTPUSER"
    password: "$SMTPPASS"
    ssl: "$SMTPSSL"
  alert_email: "$ALERTEMAIL"            # Alert recipient email
  mmonit:                               # M/Monit collector settings
    url: "https://$MMONITUSER:$MMONITPASS@$MMONITHOST/collector"
  httpd:                                # Web interface settings
    port: 2812
    ssl:
      enable: true
      pemfile: "/etc/monit/certs/monit.pem"
      allowselfcertification: true
    allows:                              # Allowed hosts
      - "localhost"
      - "$MMONITHOST"
    basic_auth:                         # Basic authentication
      user: "$LOCALUSER"
      password: "$LOCALPASS"
```

### Monitoring Configuration

Each monitoring type supports both simple and detailed formats:

```yaml
checks:
  # Website monitoring - simple list or detailed configuration
  website:
    - example.com  # Simple format
    - domain: api.example.com
      protocol: https
      port: 443
      request_path: "/health"
      status: 200
      cert_days: 30
      timeout: 10
      cycles: 1

  # Process monitoring - list with match and name
  process:
    - match: /usr/bin/myapp
      name: myapp
      memory_threshold: 70  # Optional
      cpu_threshold: 60     # Optional

  # Network interface monitoring - simple list or detailed
  network:
    - eth0  # Simple format
    - interface: wlan0
      saturation_threshold: 80
      download_threshold: "100 MB/s"
      upload_threshold: "50 MB/s"
      total_downloaded_threshold: "50 GB"
      total_uploaded_threshold: "25 GB"
      timeframe: "hour"

  # Filesystem monitoring - list with name and path
  filesystem:
    - name: root
      path: /
      space_threshold: 85    # Optional
      inode_threshold: 90    # Optional
    - name: var
      path: /var
      permission: 660
      uid: root
      gid: disk
      space_threshold: 80
      space_cycles: 5
      space_cycles_within: 15
      read_rate_mb: 1
      read_rate_mb_cycles: 50

  # System monitoring - optional hostname
  system:
    hostname: myserver

  # System updates monitoring (generates both script and monit config)
  system-updates: true
  # Or with custom configuration:
  # system-updates:
  #   name: "daily-updates-check"
  #   schedule: "0 6 * * *"  # Daily at 6 AM
  #   script_path: "/usr/local/bin/check_updates.sh"

  # Out-of-the-box service templates (no parameters needed)
  nginx: true
  apache: true
  mysql: true
  postgresql: true
  redis: true
  ssh: true
```

### Optional Parameters

**Website monitoring:**
- `protocol`: http or https (default: https)
- `port`: Port number (auto-inferred: 443 for https, 80 for http, if not specified)
- `request_path`: HTTP request path (default: "/")
- `status`: Expected HTTP status code (default: 200)
- `cert_days`: Certificate validity days (HTTPS only)
- `timeout`: Timeout in seconds (default: 30)
- `cycles`: Cycles before alerting (default: 3)

**Process monitoring:**
- `memory_threshold`: Memory usage percentage (default: not checked)
- `cpu_threshold`: CPU usage percentage (default: not checked)

**Network monitoring:**
- `saturation_threshold`: Interface saturation percentage (default: not checked)
- `download_threshold`: Download rate threshold (default: not checked)
- `upload_threshold`: Upload rate threshold (default: not checked)
- `total_downloaded_threshold`: Total downloaded data threshold (default: not checked)
- `total_uploaded_threshold`: Total uploaded data threshold (default: not checked)
- `timeframe`: Timeframe for total thresholds (default: not checked)

**Filesystem monitoring:**
- `permission`: Expected permission mode (default: not checked)
- `uid`: Expected user ID (default: not checked)
- `gid`: Expected group ID (default: not checked)
- `space_threshold`: Disk space usage percentage (default: not checked)
- `space_cycles`: Number of times space threshold must be exceeded (default: not checked)
- `space_cycles_within`: Number of cycles within which space threshold must be exceeded (default: not checked)
- `inode_threshold`: Inode usage percentage (default: not checked)
- `read_rate_mb`: Read rate threshold in MB/s (default: not checked)
- `read_rate_mb_cycles`: Cycles for read rate MB/s check (default: not checked)
- `read_rate_ops`: Read rate threshold in operations/s (default: not checked)
- `read_rate_ops_cycles`: Cycles for read rate operations/s check (default: not checked)
- `write_rate_mb`: Write rate threshold in MB/s (default: not checked)
- `write_rate_mb_cycles`: Cycles for write rate MB/s check (default: not checked)
- `write_rate_ops`: Write rate threshold in operations/s (default: not checked)
- `write_rate_ops_cycles`: Cycles for write rate operations/s check (default: not checked)
- `service_time`: Service time threshold in milliseconds (default: not checked)
- `service_time_cycles`: Number of times service time threshold must be exceeded (default: not checked)
- `service_time_cycles_within`: Number of cycles within which service time threshold must be exceeded (default: not checked)

## Available Templates

### Parameterized Templates
- **website**: HTTPS monitoring with certificate validation
- **process**: Process existence and resource monitoring
- **network**: Network interface link and saturation monitoring
- **filesystem**: Disk space and inode monitoring
- **system**: System load and memory monitoring

### System Updates Monitoring
- **system-updates**: Generates both a bash script and monit configuration for checking available system updates
  - Creates `check_updates.sh` script in `generated/bin/` directory
  - Script checks for available apt updates and exits with status 1 if updates are available
  - Monit configuration monitors the script and alerts when updates are available
  - Supports custom scheduling with cron-style format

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
  system-updates: true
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
