# Koha

This Ansible role does a Debian package based Koha installation that
supports Elasticsearch as the search engine.

## Role variables

* ```koha_enable_plugins``` - Whether to enable plugin feature in Koha
* ```koha_elasticsearch_server``` - Hostname/IP of Elasticsearch server to use
* ```koha_plack_workers``` - Amount of plack process to spawn to handle requests
* ```koha_plack_max_requests``` - Amount of requests after the plack process is restarted
* ```koha_signing_key_id``` - PGP key used to verify packages
* ```koha_keyserver``` - PGP keyserver to use
* ```koha_package_repository``` - The Debian package repository to use
* ```koha_index_config``` - Path of custom elasticsearch index configuration file
* ```koha_field_config``` - Path of custom elasticsearch field configuration file
* ```koha_index_mappings``` - Path of custom elasticsearch mappings configuration file
* ```koha_custom_index_mappings``` - Whether to use custom template file for elasticsearch index mappings
* ```koha_custom_index_config``` - Whether to use custom template file for elasticsearch index config
* ```koha_custom_field_config``` - Whether to use custom template file for elasticsearch field config
* ```koha_custom_z3950_pqf_properties``` - Whether to use custom template file for Z39.50 pqf properties
* ```koha_custom_z3950_attributes``` - Whether to use custom template file for Z39.50 attributes mappings
* ```koha_custom_z3950_config``` - Whether to use custom template config file for Z39.50
* ```koha_custom_oai_pmh``` - Whether to use custom template file for OAI-PMH settings
* ```koha_override_hourly_crons``` - Whether to override hourly cronjobs
* ```koha_override_daily_crons``` - Whether to override daily cronjobs
* ```koha_override_monthly_crons``` - Whether to override monthly cronjobs
* ```koha_override_custom_crons``` - Whether to override koha-instance custom cronjobs

## Update existing Koha configuration limits

The explicit `koha_conf` tag updates only `plack_workers` and the four report
limits in existing `koha-conf.xml` files. It accepts a scalar or list in
`koha_instance_name`, preserving each instance's database credentials, custom
settings and other XML nodes. Missing configuration files and invalid XML fail;
this maintenance entry point does not create instances or restart services.
It is skipped during an ordinary untagged installation run.

It requires `community.general.xml` on the controller and Python `lxml` on the
target. Check mode predicts changes without writing. The action delegates XML editing to that module while returning only the
field, numeric value and result. Per-instance loop labels remain visible; raw
XML, diffs and private module errors are never forwarded to callbacks. Errors
retain a safe line/column location when available. Changed files have
timestamped backups.

The full template and targeted update share role defaults: a 390-second report
SQL timeout, one duplicate report per user, one total report per user, and one
report per Koha instance. The instance limit is not a server-wide semaphore
across several Koha instances, and the report guard is a preflight check.

```sh
ansible-playbook site.yml -i inventory --tags koha_conf --check
```

## License

MIT

For output-boundary regressions, use the Python environment that runs Ansible:

```sh
python -m unittest discover -s tests
```

The targeted task validates instance names and numeric policy before printing
public labels or running the XML editor. An XML or transport failure remains a
failure; private module payloads are not exposed as diagnostic text.
