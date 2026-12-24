// java-kind: library

package com.example;

import java.util.function.Supplier;

public class FieldChain {
    static class Config {
        static final String VALUE = "x";
    }

    Supplier<String> reader() {
        return () -> Config.VALUE;
    }
}
