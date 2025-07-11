FROM alpine:3.18

RUN apk add --no-cache \
    bash \
    openssh \
    python3 \
    py3-pip

RUN adduser -D serveruser && echo "serveruser:password" | chpasswd

WORKDIR /home/serveruser

COPY . /home/serveruser
ENV FLASK_APP=server.py
RUN pip install --no-cache-dir flask
EXPOSE 8000

USER serveruser

CMD [ "/bin/sh" ]
#CMD ["python3", "-m", "flask", "run", "--host=0.0.0.0", "--port=8000"]