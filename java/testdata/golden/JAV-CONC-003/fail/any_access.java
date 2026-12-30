// java-kind: library

package com.example;

import java.text.SimpleDateFormat;

public class AnyAccess {
    public static SimpleDateFormat open;
    static SimpleDateFormat packagePrivate;
    protected static SimpleDateFormat shared;
    private static SimpleDateFormat hidden;
}
