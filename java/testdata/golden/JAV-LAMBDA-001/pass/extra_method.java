// java-kind: library

package com.example;

import java.util.function.Function;

public class ExtraMethod {
    Function<String, String> make() {
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                return a;
            }

            String helper(String b) {
                return b;
            }
        };
    }
}
