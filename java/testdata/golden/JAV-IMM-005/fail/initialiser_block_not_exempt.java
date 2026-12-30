// java-kind: library

package com.example;

import java.util.List;

public class InitialiserBlockNotExempt {
    private final List<String> names;

    {
        names = List.of("a");
    }

    public List<String> names() {
        return names;
    }
}
