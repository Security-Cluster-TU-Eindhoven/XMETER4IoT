FROM alpine:3.18

# Install OpenSSH
RUN apk add --no-cache \
    openssh \
    bash \
    python3 \
    py3-pip

RUN pip install requests

# Create a user and set a password
RUN adduser -D clientuser && echo 'clientuser:password' | chpasswd

# Set up the SSH directory and keys
RUN mkdir -p /home/clientuser/.ssh && \
    echo 'clientuser:password' | chpasswd && \
    echo 'clientuser ALL=(ALL) ALL' >> /etc/sudoers

WORKDIR /home/clientuser
COPY . /home/clientuser

RUN ssh-keygen -A

# Configure SSH to allow password authentication
RUN echo 'PermitRootLogin yes' >> /etc/ssh/sshd_config && \
    echo 'PasswordAuthentication yes' >> /etc/ssh/sshd_config
EXPOSE 22

# Start the SSH server
CMD ["/usr/sbin/sshd", "-D"]
