// java-kind: library

package com.example;

import java.util.function.Function;

public class JdkNameDeclaredTwice {
    Function<String, Integer> parser() {
        return x -> Integer.parseInt(x);
    }

    int parseInt(String s) {
        return 0;
    }

    int parseInt(long n) {
        return 0;
    }
}
