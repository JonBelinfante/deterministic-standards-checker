// java-kind: library

package com.example;

import java.util.function.Function;

public class ResourceLaterName {
    void make() throws Exception {
        try (AutoCloseable first = wrap(new Function<String, String>() {
                @Override
                public String apply(String r) {
                    return r;
                }
            });
            AutoCloseable r = null) {
            step();
        }
    }

    AutoCloseable wrap(Function<String, String> f) {
        return null;
    }

    void step() {
    }
}
