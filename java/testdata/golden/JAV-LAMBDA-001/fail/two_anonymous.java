// java-kind: library

package com.example;

import java.util.function.Function;

public class TwoAnonymous {
    Function<String, String> first() {
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                return a;
            }
        };
    }

    Function<String, String> second() {
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                return a;
            }
        };
    }
}
