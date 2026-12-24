// java-kind: library

package com.example;

import java.util.function.Function;

public class CallsEnclosingMethod {
    Function<String, String> make() {
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                return strip(a);
            }
        };
    }

    String strip(String b) {
        return b;
    }
}
