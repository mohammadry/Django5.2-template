FROM python:3.13-slim

LABEL maintainer="mohammadreza.yavar@gmail.com"

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /usr/src/app

COPY requirements/ /tmp/requirements/

RUN pip install --upgrade pip && pip install -r /tmp/requirements/dev.txt

COPY ./core .
