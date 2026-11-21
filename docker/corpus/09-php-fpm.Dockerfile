# corpus: PHP-FPM application with extensions and Composer copied from its official image; size: medium; origin: authored for this corpus
FROM composer:2.7.6 AS vendor

WORKDIR /app
COPY composer.json composer.lock ./
RUN composer install --no-dev --no-interaction --prefer-dist --no-scripts --optimize-autoloader


FROM php:8.3.8-fpm-bookworm AS runtime

RUN apt-get update \
 && apt-get install -y --no-install-recommends libicu-dev libzip-dev \
 && docker-php-ext-install -j"$(nproc)" intl opcache pdo_mysql zip \
 && rm -rf /var/lib/apt/lists/*

COPY docker/php/php.ini /usr/local/etc/php/conf.d/zz-app.ini

WORKDIR /var/www/html
COPY --from=vendor /app/vendor ./vendor
COPY --chown=www-data:www-data public/ ./public/
COPY --chown=www-data:www-data src/ ./src/
COPY --chown=www-data:www-data config/ ./config/

USER www-data
EXPOSE 9000
CMD ["php-fpm"]
