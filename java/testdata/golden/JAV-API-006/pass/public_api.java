// java-kind: library

package com.example;

import java.lang.invoke.MethodHandles;
import java.lang.reflect.Field;

public class PublicApi {
    public boolean run(Field field, Object holder) {
        MethodHandles.Lookup lookup = MethodHandles.lookup();
        return field.canAccess(holder) && lookup != null;
    }
}
