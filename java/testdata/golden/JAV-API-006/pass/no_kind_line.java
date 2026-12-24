package com.example;

import java.lang.reflect.Field;

public class NoKindLine {
    public void run(Field field) {
        field.setAccessible(true);
    }
}
