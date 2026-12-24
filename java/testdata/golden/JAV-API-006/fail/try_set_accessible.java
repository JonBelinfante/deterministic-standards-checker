// java-kind: library

package com.example;

import java.lang.reflect.Field;

public class TrySetAccessible {
    public void run(Field field) {
        field.trySetAccessible();
    }
}
