// java-kind: library

package com.example;

import java.text.SimpleDateFormat;

public class ThreadLocalFormat {
    private static final ThreadLocal<SimpleDateFormat> FORMAT =
            ThreadLocal.withInitial(() -> new SimpleDateFormat("yyyy-MM-dd"));
}
