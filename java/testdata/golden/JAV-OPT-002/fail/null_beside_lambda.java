// java-kind: library

package com.example;

import java.util.function.Function;

public class NullBesideLambda {
    public String find(String text) {
        Function<String, String> pick = name -> {
            if (name.isEmpty()) {
                return null;
            }
            return name;
        };
        if (text.isEmpty()) {
            return null;
        }
        return pick.apply(text);
    }
}
