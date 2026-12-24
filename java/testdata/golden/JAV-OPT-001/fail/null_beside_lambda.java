// java-kind: library

package com.example;

import java.util.List;
import java.util.function.Function;

public class NullBesideLambda {
    public List<String> find(List<String> names) {
        Function<String, String> pick = name -> {
            if (name.isEmpty()) {
                return null;
            }
            return name;
        };
        if (names.isEmpty()) {
            return null;
        }
        return names.stream().map(pick).toList();
    }
}
