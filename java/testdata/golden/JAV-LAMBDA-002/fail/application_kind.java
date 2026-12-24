// java-kind: application

package com.example;

import java.util.function.Function;

public class ApplicationKind {
    public static void main(String[] args) {
        parser();
    }

    static Function<String, Integer> parser() {
        return x -> Integer.parseInt(x);
    }
}
