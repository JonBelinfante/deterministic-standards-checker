// java-kind: library

package com.example;

import java.lang.reflect.AccessibleObject;

public class StaticArrayForm {
    public void run(AccessibleObject[] fields) {
        AccessibleObject.setAccessible(fields, true);
    }
}
