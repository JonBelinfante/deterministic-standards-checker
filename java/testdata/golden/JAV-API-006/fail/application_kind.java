// java-kind: application

package com.example;

import java.lang.reflect.Field;

public class ApplicationKind {
    public void run(Field field) {
        field.setAccessible(true);
    }
}
