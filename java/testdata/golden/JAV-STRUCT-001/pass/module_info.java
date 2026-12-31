// java-kind: library

module com.example.app {
    requires java.logging;
    requires transitive java.sql;
    requires static java.compiler;
    exports com.example.app;
    exports com.example.app.internal to com.example.tools, com.example.tests;
    opens com.example.app.model;
    opens com.example.app.data to com.example.tools;
    uses com.example.spi.Codec;
    provides com.example.spi.Codec with com.example.app.PlainCodec, com.example.app.FastCodec;
}
