// java-kind: library

package com.example;

import java.util.function.ToDoubleBiFunction;

public class IfaceToDoubleBiFunction {
    ToDoubleBiFunction<String, String> make() {
        return new ToDoubleBiFunction<String, String>() {
            @Override
            public double applyAsDouble(String a, String b) {
                return 1.0;
            }
        };
    }
}
