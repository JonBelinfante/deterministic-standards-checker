// java-kind: application

package com.example;

import java.util.function.Function;

public class ApplicationKind {
    public static void main(String[] args) {
        make();
    }

    static Function<String, String> make() {
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                return a;
            }
        };
    }
}
