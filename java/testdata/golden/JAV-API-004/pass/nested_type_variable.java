// java-kind: library

package com.example;

import java.util.Map;

public class NestedTypeVariable {
    private Map.Vector field;

    public void run() {
        Map.Vector local = field;
        field.exit(1);
        local.halt(2);
    }
}
