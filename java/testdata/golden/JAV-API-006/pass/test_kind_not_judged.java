// java-kind: test

package com.example;

import java.lang.reflect.Field;

public class TestKindNotJudgedTest {
    public void run(Field field) {
        field.setAccessible(true);
    }
}
