// java-kind: library

package com.example;

import java.lang.reflect.Field;

public class SetAccessibleFalse {
    public void run(Field field) {
        field.setAccessible(false);
    }
}
