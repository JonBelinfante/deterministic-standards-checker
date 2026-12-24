package com.example;

import java.util.function.Function;

public class NoKindLine {
    Function<String, String> make() {
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                return a;
            }
        };
    }
}
