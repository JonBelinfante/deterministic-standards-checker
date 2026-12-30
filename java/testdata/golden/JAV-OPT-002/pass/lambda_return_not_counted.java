// java-kind: library

package com.example;

import java.util.function.Function;

public class LambdaReturnNotCounted {
    public String find(String text) {
        Function<String, String> pick = name -> {
            if (name.isEmpty()) {
                return null;
            }
            return name;
        };
        return pick.apply(text);
    }
}
