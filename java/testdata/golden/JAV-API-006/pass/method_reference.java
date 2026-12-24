// java-kind: library

package com.example;

import java.lang.reflect.Field;
import java.util.function.Predicate;

public class MethodReference {
    public void run() {
        Predicate<Field> opener = Field::trySetAccessible;
    }
}
