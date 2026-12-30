// java-kind: library

package com.example;

import java.text.DateFormat;
import java.text.SimpleDateFormat;

public interface InterfaceInitialiserOnly {
    DateFormat FORMAT = new SimpleDateFormat("yyyy-MM-dd");
}
