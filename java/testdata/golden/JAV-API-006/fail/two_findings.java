// java-kind: library

package com.example;

import java.lang.reflect.Field;

public class TwoFindings {
    public void run(Field first, Field second) {
        first.setAccessible(true);
        second.trySetAccessible();
    }
}
