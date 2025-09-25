FROM alpine:3.18

RUN apk add --no-cache \
    bash \
    openssh \
    python3 \
    py3-pip \
    sudo \
    powertop

RUN adduser -D serveruser && echo "serveruser:password" | chpasswd

# Set up the SSH directory and keys
RUN mkdir -p /home/serveruser/.ssh && \
    echo 'serveruser:password' | chpasswd && \
    echo 'serveruser ALL=(ALL) ALL' >> /etc/sudoers

WORKDIR /home/serveruser
COPY . /home/serveruser

RUN ssh-keygen -A

# Configure SSH to allow password authentication
RUN echo 'PermitRootLogin yes' >> /etc/ssh/sshd_config && \
    echo 'PasswordAuthentication yes' >> /etc/ssh/sshd_config

EXPOSE 22

COPY . /home/serveruser
ENV FLASK_APP=server.py
RUN pip install --no-cache-dir flask
EXPOSE 8000

# Start the SSH server
CMD ["/usr/sbin/sshd", "-D"]