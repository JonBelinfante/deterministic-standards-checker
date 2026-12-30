// java-kind: library

package com.example;

import java.lang.reflect.Field;

public class SetAccessible {
    public void run(Field field) {
        field.setAccessible(true);
    }
}
