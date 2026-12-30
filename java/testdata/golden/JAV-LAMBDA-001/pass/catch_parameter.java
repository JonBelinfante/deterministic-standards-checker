// java-kind: library

package com.example;

import java.util.function.Function;

public class CatchParameter {
    Function<String, String> make() {
        try {
            step();
        } catch (RuntimeException e) {
            return new Function<String, String>() {
                @Override
                public String apply(String e) {
                    return e;
                }
            };
        }
        return null;
    }

    void step() {
    }
}
