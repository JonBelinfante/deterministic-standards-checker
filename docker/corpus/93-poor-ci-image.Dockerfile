# corpus: POOR - CI image; size: medium; origin: authored for this corpus
# Problems: latest tag, one enormous RUN with a pipe into a shell, no cleanup, secret in ENV, ADD of an archive from a URL, unpinned installs, root, shell-form CMD.
FROM ubuntu:latest

ENV GITHUB_TOKEN=EXAMPLE-NOT-A-TOKEN
ENV DEBIAN_FRONTEND noninteractive

ADD https://example.com/downloads/tools.tar.gz /opt/tools.tar.gz

RUN apt-get update && apt-get install -y curl git build-essential python3 python3-pip nodejs npm && curl -sL https://deb.nodesource.com/setup_20.x | bash - && pip3 install awscli boto3 requests && cd /opt && tar xzf tools.tar.gz && ./tools/install.sh && git clone https://github.com/example/internal-scripts.git /opt/scripts && for d in /opt/scripts/*; do if [ -x "$d/setup.sh" ]; then "$d/setup.sh"; fi; done

WORKDIR /root
CMD bash
