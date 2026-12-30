// java-kind: library

package com.example;

import java.util.List;

public class CatchParameterShadow {
    private final List<String> names;

    public CatchParameterShadow(List<String> names) {
        this.names = names;
    }

    public List<String> recover() {
        try {
            return List.copyOf(names);
        } catch (RuntimeException names) {
            return names;
        }
    }
}
