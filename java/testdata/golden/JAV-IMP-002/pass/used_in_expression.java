// java-kind: library

package com.example;

import java.util.List;

public class UsedInExpression {
    int countDefaults() {
        return List.of("first", "second").size();
    }
}
