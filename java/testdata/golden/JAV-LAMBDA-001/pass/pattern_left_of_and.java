// java-kind: library

package com.example;

import java.util.function.Function;

public class PatternLeftOfAnd {
    boolean check(Object o) {
        return o instanceof String s && use(new Function<String, String>() {
            @Override
            public String apply(String s) {
                return s;
            }
        });
    }

    boolean use(Function<String, String> f) {
        return f != null;
    }
}
