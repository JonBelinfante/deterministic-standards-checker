// java-kind: library

package com.example;

import java.util.function.Function;

public class InnerLambdaClash {
    Function<String, String> make(String e) {
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                Function<String, String> f = e -> e;
                return f.apply(a);
            }
        };
    }
}
