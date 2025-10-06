#!/usr/bin/env python3
"""
Monit Generator - Generate Monit configuration files from YAML using default templates
"""

import argparse
import os
import sys
from pathlib import Path
from typing import Dict, Any, List
import re

import yaml
from jinja2 import Environment, FileSystemLoader
from dotenv import load_dotenv


class MonitGenerator:
    """Generate Monit configurations from YAML using default templates."""
    
    def __init__(self, templates_dir: str = "templates", output_dir: str = "generated"):
        self.templates_dir = Path(templates_dir)
        self.output_dir = Path(output_dir)
        
        # Ensure directories exist
        self.templates_dir.mkdir(exist_ok=True)
        self.output_dir.mkdir(exist_ok=True)
        
        # Initialize Jinja2 environment
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            trim_blocks=True,
            lstrip_blocks=True
        )
        
        # Load .env file if it exists
        self.load_env_file()
    
    def load_env_file(self):
        """Load environment variables from .env file if it exists."""
        env_file = Path('.env')
        if env_file.exists():
            load_dotenv(env_file)
    
    def resolve_env_variables(self, content: str) -> str:
        """Resolve environment variables in content like $VAR or ${VAR}."""
        def replace_var(match):
            var_name = match.group(1)
            return os.getenv(var_name, match.group(0))  # Return original if not found
        
        # Replace $VAR and ${VAR} patterns
        content = re.sub(r'\$\{([^}]+)\}', replace_var, content)
        content = re.sub(r'\$([A-Za-z_][A-Za-z0-9_]*)', replace_var, content)
        return content
    
    def load_config(self, config_file: str) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        config_path = Path(config_file)
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    
    def render_template(self, template_name: str, context: Dict[str, Any]) -> str:
        """Render Jinja2 template with given context and resolve environment variables."""
        template = self.jinja_env.get_template(template_name)
        content = template.render(**context)
        return self.resolve_env_variables(content)
    
    def generate_config(self, content: str, output_filename: str) -> Path:
        """Write generated content to output file."""
        output_path = self.output_dir / output_filename
        
        with open(output_path, 'w') as f:
            f.write(content)
        
        return output_path

    def generate_updates_script(self, config: Dict[str, Any]) -> Path:
        """Generate the check_updates.sh script."""
        # Create bin directory
        bin_dir = self.output_dir / 'bin'
        bin_dir.mkdir(parents=True, exist_ok=True)
        
        # Render the script template
        script_content = self.render_template('check_updates.sh.j2', config)
        
        # Write the script
        script_path = bin_dir / 'check_updates.sh'
        with open(script_path, 'w') as f:
            f.write(script_content)
        
        # Make the script executable
        script_path.chmod(0o755)
        
        return script_path
    
    def create_symlink(self, config_file: Path, target_dir: str = "/etc/monit/conf-enabled") -> None:
        """Create symlink to monit conf-enabled directory."""
        target_path = Path(target_dir)
        if not target_path.exists():
            print(f"Warning: Target directory {target_dir} does not exist")
            return
        
        symlink_path = target_path / config_file.name
        if symlink_path.exists():
            print(f"Warning: Symlink {symlink_path} already exists")
            return
        
        try:
            symlink_path.symlink_to(config_file.absolute())
            print(f"Created symlink: {symlink_path} -> {config_file}")
        except PermissionError:
            print(f"Error: Permission denied creating symlink in {target_dir}")
        except Exception as e:
            print(f"Error creating symlink: {e}")
    
    def process_checks(self, checks: Dict[str, Any]) -> str:
        """Process all checks from configuration and generate monit config."""
        all_configs = []
        
        # Process website checks (list of domains with optional parameters)
        if 'website' in checks:
            for website_config in checks['website']:
                if isinstance(website_config, dict):
                    # Use provided parameters with defaults
                    protocol = website_config.get('protocol', 'https')
                    port = website_config.get('port')
                    if not port:
                        # Infer port from protocol
                        port = 443 if protocol == 'https' else 80
                    
                    context = {
                        'domain': website_config.get('domain'),
                        'protocol': protocol,
                        'port': port,
                        'request_path': website_config.get('request_path', '/'),
                        'status': website_config.get('status', 200),
                        'cert_days': website_config.get('cert_days'),
                        'timeout': website_config.get('timeout', 30),
                        'cycles': website_config.get('cycles', 3)
                    }
                else:
                    # Simple string format: just domain with defaults
                    context = {
                        'domain': website_config,
                        'protocol': 'https',
                        'port': 443,  # Inferred from https protocol
                        'request_path': '/',
                        'status': 200,
                        'timeout': 30,
                        'cycles': 3
                    }
                config = self.render_template('website.monit.j2', context)
                all_configs.append(config)
        
        # Process process checks (list with match and name)
        if 'process' in checks:
            for proc_config in checks['process']:
                if isinstance(proc_config, dict):
                    # Add optional parameters
                    context = {
                        'name': proc_config.get('name'),
                        'match': proc_config.get('match'),
                        'memory_threshold': proc_config.get('memory_threshold'),
                        'cpu_threshold': proc_config.get('cpu_threshold')
                    }
                else:
                    # Simple string format: use as both name and match
                    context = {
                        'name': proc_config,
                        'match': proc_config
                    }
                config = self.render_template('process.monit.j2', context)
                all_configs.append(config)
        
        # Process network checks (list of interfaces with optional parameters)
        if 'network' in checks:
            for network_config in checks['network']:
                if isinstance(network_config, dict):
                    # Use provided parameters
                    context = {
                        'interface': network_config.get('interface'),
                        'saturation_threshold': network_config.get('saturation_threshold'),
                        'download_threshold': network_config.get('download_threshold'),
                        'upload_threshold': network_config.get('upload_threshold'),
                        'total_downloaded_threshold': network_config.get('total_downloaded_threshold'),
                        'total_uploaded_threshold': network_config.get('total_uploaded_threshold'),
                        'timeframe': network_config.get('timeframe')
                    }
                else:
                    # Simple string format: just interface
                    context = {
                        'interface': network_config
                    }
                config = self.render_template('network.monit.j2', context)
                all_configs.append(config)
        
        # Process filesystem checks (list with name and path)
        if 'filesystem' in checks:
            for fs_config in checks['filesystem']:
                # Add all optional parameters
                context = {
                    'name': fs_config.get('name'),
                    'path': fs_config.get('path'),
                    'permission': fs_config.get('permission'),
                    'uid': fs_config.get('uid'),
                    'gid': fs_config.get('gid'),
                    'space_threshold': fs_config.get('space_threshold'),
                    'space_cycles': fs_config.get('space_cycles'),
                    'space_cycles_within': fs_config.get('space_cycles_within'),
                    'inode_threshold': fs_config.get('inode_threshold'),
                    'read_rate_mb': fs_config.get('read_rate_mb'),
                    'read_rate_mb_cycles': fs_config.get('read_rate_mb_cycles'),
                    'read_rate_ops': fs_config.get('read_rate_ops'),
                    'read_rate_ops_cycles': fs_config.get('read_rate_ops_cycles'),
                    'write_rate_mb': fs_config.get('write_rate_mb'),
                    'write_rate_mb_cycles': fs_config.get('write_rate_mb_cycles'),
                    'write_rate_ops': fs_config.get('write_rate_ops'),
                    'write_rate_ops_cycles': fs_config.get('write_rate_ops_cycles'),
                    'service_time': fs_config.get('service_time'),
                    'service_time_cycles': fs_config.get('service_time_cycles'),
                    'service_time_cycles_within': fs_config.get('service_time_cycles_within')
                }
                config = self.render_template('filesystem.monit.j2', context)
                all_configs.append(config)
        
        # Process system checks (optional hostname)
        if 'system' in checks:
            system_config = checks['system']
            if isinstance(system_config, dict) and 'hostname' in system_config:
                config = self.render_template('system.monit.j2', system_config)
            else:
                # Default hostname
                config = self.render_template('system.monit.j2', {'hostname': 'localhost'})
            all_configs.append(config)
        
        # Process system-updates (generates both script and monit config)
        if 'system-updates' in checks and checks['system-updates']:
            updates_config = checks['system-updates']
            if isinstance(updates_config, dict):
                # Generate the bash script
                self.generate_updates_script(updates_config)
                # Generate the monit config
                config = self.render_template('system-updates.monit.j2', updates_config)
            else:
                # Simple boolean true - use defaults
                self.generate_updates_script({})
                config = self.render_template('system-updates.monit.j2', {})
            all_configs.append(config)
        
        # Process out-of-the-box service templates
        service_templates = ['nginx', 'apache', 'mysql', 'postgresql', 'redis', 'ssh']
        for service in service_templates:
            if service in checks and checks[service]:
                config = self.render_template(f'{service}.monit.j2', {})
                all_configs.append(config)
        
        return '\n\n'.join(all_configs)
    
    def generate_from_yaml(self, config_file: str) -> Path:
        """Generate monit configuration from YAML file."""
        config_data = self.load_config(config_file)
        
        # Create config-specific output directory
        config_name = Path(config_file).stem
        config_output_dir = self.output_dir / config_name
        
        # Remove existing directory and recreate clean version
        if config_output_dir.exists():
            import shutil
            shutil.rmtree(config_output_dir)
        config_output_dir.mkdir(parents=True, exist_ok=True)
        
        # Temporarily update output directory for this generation
        original_output_dir = self.output_dir
        self.output_dir = config_output_dir
        
        try:
            # Generate default configuration if present
            default_config_content = ""
            if 'default' in config_data:
                default_config_content = self.render_template('default.monit.j2', config_data['default'])
            
            # Generate checks configuration if present
            checks_config_content = ""
            if 'checks' in config_data:
                checks_config_content = self.process_checks(config_data['checks'])
            
            # Combine default and checks configurations
            if default_config_content and checks_config_content:
                monit_config_content = default_config_content + "\n\n" + checks_config_content
            elif default_config_content:
                monit_config_content = default_config_content
            elif checks_config_content:
                monit_config_content = checks_config_content
            else:
                raise ValueError("Configuration must have either a 'default' or 'checks' section")
            
            # Write to output file
            output_filename = config_name + '.monit'
            return self.generate_config(monit_config_content, output_filename)
        
        finally:
            # Restore original output directory
            self.output_dir = original_output_dir


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description='Generate Monit configuration from YAML using default templates')
    parser.add_argument('config_file', nargs='?', help='YAML configuration file')
    parser.add_argument('--templates-dir', default='templates', help='Templates directory')
    parser.add_argument('--output-dir', default='generated', help='Output directory')
    parser.add_argument('--link', action='store_true', help='Create symlink to /etc/monit/conf-enabled/')
    parser.add_argument('--list-templates', action='store_true', help='List available templates')
    
    args = parser.parse_args()
    
    if args.list_templates:
        templates_dir = Path(args.templates_dir)
        if templates_dir.exists():
            print("Available templates:")
            for template_file in templates_dir.glob('*.monit.j2'):
                template_name = template_file.stem
                print(f"  {template_name}")
        else:
            print("No templates found")
        return 0
    
    if not args.config_file:
        parser.error("config_file is required unless using --list-templates")
    
    try:
        generator = MonitGenerator(
            templates_dir=args.templates_dir,
            output_dir=args.output_dir
        )
        
        # Generate monit configuration
        config_file = generator.generate_from_yaml(args.config_file)
        print(f"Generated config: {config_file}")
        
        if args.link:
            generator.create_symlink(config_file)
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
