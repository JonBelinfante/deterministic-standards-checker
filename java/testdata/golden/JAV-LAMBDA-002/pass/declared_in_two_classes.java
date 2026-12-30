// java-kind: library

package com.example;

import java.util.function.Function;

public class DeclaredInTwoClasses {
    Function<String, String> make() {
        return x -> convert(x);
    }

    String convert(String s) {
        return s;
    }

    static class Helper {
        String convert(String s) {
            return s;
        }
    }
}
