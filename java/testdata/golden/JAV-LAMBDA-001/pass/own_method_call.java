// java-kind: library

package com.example;

import java.util.function.Function;

public class OwnMethodCall {
    Function<String, String> make() {
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                if (a.isEmpty()) {
                    return a;
                }
                return apply(a.substring(1));
            }
        };
    }
}
