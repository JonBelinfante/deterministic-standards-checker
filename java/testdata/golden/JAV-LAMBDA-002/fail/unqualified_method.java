// java-kind: library

package com.example;

import java.util.function.Function;

public class UnqualifiedMethod {
    Function<String, String> make() {
        return x -> convert(x);
    }

    String convert(String s) {
        return s;
    }
}
