# corpus: FAIL (PKG) derived from 09-php-fpm: `apt-get update` in its own `RUN`; origin: authored for this corpus
FROM composer:2.7.6 AS vendor

WORKDIR /app
COPY composer.json composer.lock ./
RUN composer install --no-dev --no-interaction --prefer-dist --no-scripts --optimize-autoloader


FROM php:8.3.8-fpm-bookworm AS runtime

RUN apt-get update
RUN apt-get install -y --no-install-recommends libicu-dev libzip-dev \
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
