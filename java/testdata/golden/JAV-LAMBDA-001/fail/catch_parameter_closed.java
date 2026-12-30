// java-kind: library

package com.example;

import java.util.function.Function;

public class CatchParameterClosed {
    Function<String, String> make() {
        try {
            step();
        } catch (RuntimeException e) {
            step();
        }
        return new Function<String, String>() {
            @Override
            public String apply(String e) {
                return e;
            }
        };
    }

    void step() {
    }
}
