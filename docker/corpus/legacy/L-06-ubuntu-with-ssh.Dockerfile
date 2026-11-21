# corpus: LEGACY-STYLE BAD - a server image with SSH; origin: authored for this corpus
FROM ubuntu:16.04

RUN apt-get update && apt-get install -y openssh-server supervisor curl wget vim
RUN mkdir /var/run/sshd
RUN echo 'root:changeme' | chpasswd
RUN sed -i 's/PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config

EXPOSE 22 80
CMD ["/usr/bin/supervisord", "-n"]
