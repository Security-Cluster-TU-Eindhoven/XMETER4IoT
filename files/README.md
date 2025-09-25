# Output files

For executing tests specified in `config/my_config.json`, the following outputs will be stored in this directory:

* `files/my_config/inputs/<test_name>/` stores the file inputs for all devices for all experiments in a given test. This cannot be split by experiment, as one input may be used for several experiments.
* `files/my_config/measurements/<test_name>/<experiment_id>/` stores the measurements made on the various devices.

## Git tracking
To limit the size of this Git repository, directories in `files/` are ignored by default.
JSON output files are not ignored and should be tracked in Git.