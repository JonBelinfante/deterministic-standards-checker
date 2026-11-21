# corpus: LEGACY-STYLE BAD - WAR deployed to Tomcat; origin: authored for this corpus
FROM tomcat:9

ADD target/shop.war /usr/local/tomcat/webapps/shop.war
RUN chmod -R 777 /usr/local/tomcat/webapps

EXPOSE 8080
CMD ["catalina.sh", "run"]
