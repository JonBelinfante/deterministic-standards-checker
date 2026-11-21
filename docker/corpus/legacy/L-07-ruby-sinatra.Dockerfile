# corpus: LEGACY-STYLE BAD - Sinatra app; origin: authored for this corpus
FROM ruby:2.5

RUN apt-get update -qq && apt-get install -y build-essential

WORKDIR /myapp
COPY Gemfile Gemfile.lock ./
RUN bundle install

COPY . .

EXPOSE 4567
CMD ["ruby", "app.rb", "-o", "0.0.0.0"]
