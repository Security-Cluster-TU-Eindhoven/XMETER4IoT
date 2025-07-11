FROM alpine:3.18

RUN apk add --no-cache \
    bash \
    openssh \
    python3 \
    py3-pip

RUN pip install requests

RUN adduser -D clientuser && echo "clientuser:password" | chpasswd

WORKDIR /home/clientuser
COPY . /home/clientuser

USER clientuser

CMD [ "/bin/sh" ]
#ENTRYPOINT [ "python3" ]