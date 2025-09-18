# SSH Connection

The SSH Connection requires the following connection details in the config file:
- `host`: Either hostname or IP adres of the device
- `port`: Port on which the SSH server is listening on the device. By default SSH listens on port 22.
- `username`: User to connect to using SSH.
- `password`: SSH password of the user. If key authentication is set up, this can be left out.

## Inputs/parameters
Input values for the program are stored in `/tmp`. The file is `<name>.in`. The program will need to read these files.

## Outputs/meausrements
Measurements should be stored in `/tmp`, and can be retrieved by filename.