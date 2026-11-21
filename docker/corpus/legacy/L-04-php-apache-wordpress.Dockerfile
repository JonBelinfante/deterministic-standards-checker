# corpus: LEGACY-STYLE BAD - PHP and Apache site; origin: authored for this corpus
FROM php:apache

ENV DB_HOST=db DB_USER=wp DB_PASSWORD=wp-secret-2020

RUN apt-get update && apt-get install -y git unzip libpng-dev libjpeg-dev libzip-dev vim curl
RUN docker-php-ext-install gd mysqli zip
RUN a2enmod rewrite

COPY . /var/www/html/
RUN chown -R www-data:www-data /var/www/html && chmod -R 777 /var/www/html/wp-content

EXPOSE 80
