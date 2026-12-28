// java-kind: library

package com.example;

import java.util.Map;

public class NestedTypeVariable {
    private Map.Vector field;

    public void run() {
        Map.Vector local = field;
        field.exec("ls");
        local.exec("pwd");
    }
}
