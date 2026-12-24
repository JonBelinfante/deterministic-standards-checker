// java-kind: library

package com.example;

import java.util.function.Function;

public class OverloadedMethod {
    Function<String, String> make() {
        return x -> convert(x);
    }

    String convert(String s) {
        return s;
    }

    String convert(int n) {
        return "n";
    }
}
