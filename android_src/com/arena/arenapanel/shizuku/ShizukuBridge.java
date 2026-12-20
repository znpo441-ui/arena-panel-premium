package com.arena.arenapanel.shizuku;

import android.app.Activity;
import android.content.ComponentName;
import android.content.Context;
import android.content.ContentValues;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.ServiceConnection;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.graphics.PixelFormat;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.os.IBinder;
import android.os.Parcel;
import android.os.RemoteException;
import android.provider.Settings;
import android.provider.MediaStore;
import android.util.DisplayMetrics;
import android.view.Display;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowManager;
import android.widget.Toast;

import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;

import rikka.shizuku.Shizuku;

public final class ShizukuBridge {

    private static final String DESCRIPTOR =
            "com.arena.arenapanel.shizuku.IShizukuService";
    private static final int TRANSACTION_LIST_APPS = IBinder.FIRST_CALL_TRANSACTION;
    private static final int TRANSACTION_STOP_APP =
            IBinder.FIRST_CALL_TRANSACTION + 1;
    private static final int TRANSACTION_ROTATE_SCREEN =
            IBinder.FIRST_CALL_TRANSACTION + 2;
    private static final int TRANSACTION_RESTORE_ROTATION =
            IBinder.FIRST_CALL_TRANSACTION + 3;

    private static volatile IBinder serviceBinder;
    private static boolean binding;
    private static WindowManager overlayWindowManager;
    private static View rotationOverlay;
    private static boolean rotationWasChanged;
    private static volatile int horizontalRotationDegrees;
    private static volatile int verticalRotationDegrees;
    private static float gestureStartX;
    private static float gestureStartY;

    private static final ServiceConnection SERVICE_CONNECTION =
            new ServiceConnection() {
                @Override
                public void onServiceConnected(
                        ComponentName name, IBinder binder) {
                    serviceBinder = binder;
                    binding = false;
                }

                @Override
                public void onServiceDisconnected(ComponentName name) {
                    serviceBinder = null;
                    binding = false;
                }
            };

    private ShizukuBridge() {
    }

    public static synchronized void bind(Context context) {
        requirePermission();
        if (serviceBinder != null || binding) {
            return;
        }
        Shizuku.UserServiceArgs args = new Shizuku.UserServiceArgs(
                new ComponentName(
                        context.getPackageName(),
                        ShizukuUserService.class.getName()
                )
        ).daemon(false)
                .tag("arena-panel-background-apps")
                .processNameSuffix("arena_service")
                .version(1);
        binding = true;
        try {
            Shizuku.bindUserService(args, SERVICE_CONNECTION);
        } catch (Exception error) {
            binding = false;
            throw error;
        }
    }

    public static boolean isConnected() {
        return serviceBinder != null && serviceBinder.isBinderAlive();
    }

    public static String getDisplayInfo(Context context) {
        WindowManager manager = (WindowManager) context.getSystemService(
                Context.WINDOW_SERVICE
        );
        Display display = manager.getDefaultDisplay();
        DisplayMetrics metrics = new DisplayMetrics();
        display.getRealMetrics(metrics);
        return metrics.widthPixels + "x" + metrics.heightPixels
                + "|" + Math.round(display.getRefreshRate());
    }

    public static String getBatteryInfo(Context context) {
        Intent battery = context.registerReceiver(
                null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED)
        );
        if (battery == null) {
            return "Unavailable";
        }
        int level = battery.getIntExtra("level", -1);
        int scale = battery.getIntExtra("scale", -1);
        int temperature = battery.getIntExtra("temperature", -1);
        if (level < 0 || scale <= 0) {
            return "Unavailable";
        }
        String result = (level * 100 / scale) + "%";
        if (temperature >= 0) {
            result += " | " + (temperature / 10.0f) + " C";
        }
        return result;
    }

    public static String getDeviceInfo() {
        String abi = Build.SUPPORTED_ABIS.length > 0
                ? Build.SUPPORTED_ABIS[0]
                : "Unknown ABI";
        return "Android " + Build.VERSION.RELEASE + " | " + abi;
    }

    public static String publishScreenshot(Context context, String path)
            throws IOException {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) {
            return "";
        }

        ContentValues values = new ContentValues();
        values.put(
                MediaStore.Images.Media.DISPLAY_NAME,
                new java.io.File(path).getName()
        );
        values.put(MediaStore.Images.Media.MIME_TYPE, "image/png");
        values.put(
                MediaStore.Images.Media.RELATIVE_PATH,
                Environment.DIRECTORY_PICTURES + "/Arena Panel"
        );
        Uri uri = context.getContentResolver().insert(
                MediaStore.Images.Media.EXTERNAL_CONTENT_URI,
                values
        );
        if (uri == null) {
            throw new IOException("Unable to create image in Gallery");
        }

        try (InputStream input = new FileInputStream(path);
             OutputStream output = context.getContentResolver()
                     .openOutputStream(uri)) {
            if (output == null) {
                throw new IOException("Unable to open image in Gallery");
            }
            byte[] buffer = new byte[8192];
            int count;
            while ((count = input.read(buffer)) != -1) {
                output.write(buffer, 0, count);
            }
        } catch (IOException | RuntimeException error) {
            context.getContentResolver().delete(uri, null, null);
            throw error;
        }
        return uri.toString();
    }

    public static String listUserApps() throws RemoteException {
        Parcel data = Parcel.obtain();
        Parcel reply = Parcel.obtain();
        try {
            data.writeInterfaceToken(DESCRIPTOR);
            transact(TRANSACTION_LIST_APPS, data, reply);
            return reply.readString();
        } finally {
            reply.recycle();
            data.recycle();
        }
    }

    public static String stopUserApp(
            String packageName, String ownPackageName) throws RemoteException {
        Parcel data = Parcel.obtain();
        Parcel reply = Parcel.obtain();
        try {
            data.writeInterfaceToken(DESCRIPTOR);
            data.writeString(packageName);
            data.writeString(ownPackageName);
            transact(TRANSACTION_STOP_APP, data, reply);
            return reply.readString();
        } finally {
            reply.recycle();
            data.recycle();
        }
    }

    public static boolean canDrawOverlays(Context context) {
        return Build.VERSION.SDK_INT < Build.VERSION_CODES.M
                || Settings.canDrawOverlays(context);
    }

    public static void requestOverlayPermission(Activity activity) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            Intent intent = new Intent(
                    Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                    Uri.parse("package:" + activity.getPackageName())
            );
            activity.startActivity(intent);
        }
    }

    public static boolean showRotationGestureOverlay(
            Context context,
            int configuredHorizontalDegrees,
            int configuredVerticalDegrees) {
        if (!isValidRotationAngle(configuredHorizontalDegrees)
                || !isValidRotationAngle(configuredVerticalDegrees)) {
            throw new IllegalArgumentException("Invalid rotation angle");
        }
        horizontalRotationDegrees = configuredHorizontalDegrees;
        verticalRotationDegrees = configuredVerticalDegrees;
        if (!canDrawOverlays(context)) {
            return false;
        }
        if (rotationOverlay != null) {
            return true;
        }

        Context appContext = context.getApplicationContext();
        overlayWindowManager = (WindowManager) appContext.getSystemService(
                Context.WINDOW_SERVICE
        );
        View gestureArea = new View(appContext);
        gestureArea.setBackgroundColor(Color.TRANSPARENT);
        gestureArea.setAlpha(0f);
        gestureArea.setClickable(true);
        gestureArea.setOnTouchListener(
                (view, event) -> handleRotationGesture(event, appContext)
        );
        int width = Math.round(
                appContext.getResources().getDisplayMetrics().density * 56
        );
        int height = Math.round(
                appContext.getResources().getDisplayMetrics().density * 144
        );
        int type = Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
                ? WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
                : WindowManager.LayoutParams.TYPE_SYSTEM_ALERT;
        WindowManager.LayoutParams params = new WindowManager.LayoutParams(
                width,
                height,
                type,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE
                        | WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL,
                PixelFormat.TRANSLUCENT
        );
        params.alpha = 0f;
        params.gravity = Gravity.RIGHT | Gravity.CENTER_VERTICAL;
        params.x = Math.round(
                appContext.getResources().getDisplayMetrics().density * 8
        );
        try {
            overlayWindowManager.addView(gestureArea, params);
            rotationOverlay = gestureArea;
            return true;
        } catch (RuntimeException error) {
            overlayWindowManager = null;
            throw error;
        }
    }

    private static boolean handleRotationGesture(
            MotionEvent event, Context context) {
        if (event.getActionMasked() == MotionEvent.ACTION_DOWN) {
            gestureStartX = event.getRawX();
            gestureStartY = event.getRawY();
            return true;
        }
        if (event.getActionMasked() == MotionEvent.ACTION_UP) {
            float deltaX = event.getRawX() - gestureStartX;
            float deltaY = event.getRawY() - gestureStartY;
            float threshold = context.getResources()
                    .getDisplayMetrics().density * 36;
            int degrees = 0;
            int direction = 0;
            if (Math.abs(deltaY) > Math.abs(deltaX)) {
                if (deltaY <= -threshold) {
                    degrees = verticalRotationDegrees;
                    direction = -1;
                } else if (deltaY >= threshold) {
                    degrees = verticalRotationDegrees;
                    direction = 1;
                }
            } else if (Math.abs(deltaX) > Math.abs(deltaY)) {
                if (deltaX <= -threshold) {
                    degrees = horizontalRotationDegrees;
                    direction = -1;
                } else if (deltaX >= threshold) {
                    degrees = horizontalRotationDegrees;
                    direction = 1;
                }
            }
            if (degrees != 0) {
                try {
                    rotateScreen(degrees, direction);
                } catch (Exception error) {
                    Toast.makeText(
                            context,
                            error.getMessage(),
                            Toast.LENGTH_LONG
                    ).show();
                }
            }
            return true;
        }
        return true;
    }

    private static boolean isValidRotationAngle(int degrees) {
        return degrees == 90 || degrees == 180 || degrees == 270;
    }

    public static void hideRotationOverlay() {
        if (rotationWasChanged) {
            try {
                restoreScreenRotation();
            } catch (Exception error) {
                if (hasRotationOverlay()) {
                    Toast.makeText(
                            rotationOverlay.getContext(),
                            "Could not restore auto-rotation: "
                                    + error.getMessage(),
                            Toast.LENGTH_LONG
                    ).show();
                }
            }
        }
        if (hasRotationOverlay()) {
            try {
                overlayWindowManager.removeView(rotationOverlay);
            } catch (RuntimeException error) {
                Toast.makeText(
                        rotationOverlay.getContext(),
                        "Could not close rotate button: " + error.getMessage(),
                        Toast.LENGTH_LONG
                ).show();
            }
        }
        rotationOverlay = null;
        overlayWindowManager = null;
    }

    private static boolean hasRotationOverlay() {
        return rotationOverlay != null && overlayWindowManager != null;
    }

    public static String rotateScreen(int degrees, int direction)
            throws RemoteException {
        Parcel data = Parcel.obtain();
        Parcel reply = Parcel.obtain();
        try {
            data.writeInterfaceToken(DESCRIPTOR);
            data.writeInt(degrees);
            data.writeInt(direction);
            rotationWasChanged = true;
            transact(TRANSACTION_ROTATE_SCREEN, data, reply);
            String result = reply.readString();
            return result;
        } finally {
            reply.recycle();
            data.recycle();
        }
    }

    private static String rotationTransaction(int code)
            throws RemoteException {
        Parcel data = Parcel.obtain();
        Parcel reply = Parcel.obtain();
        try {
            data.writeInterfaceToken(DESCRIPTOR);
            transact(code, data, reply);
            return reply.readString();
        } finally {
            reply.recycle();
            data.recycle();
        }
    }

    private static void transact(int code, Parcel data, Parcel reply)
            throws RemoteException {
        requirePermission();
        IBinder binder = serviceBinder;
        if (binder == null || !binder.isBinderAlive()) {
            throw new IllegalStateException(
                    "Shizuku background-app service is not connected"
            );
        }
        if (!binder.transact(code, data, reply, 0)) {
            throw new RemoteException("Shizuku service rejected the request");
        }
        reply.readException();
    }

    private static void requirePermission() {
        if (!Shizuku.pingBinder()
                || Shizuku.checkSelfPermission()
                != PackageManager.PERMISSION_GRANTED) {
            throw new SecurityException(
                    "Shizuku permission is not currently granted"
            );
        }
    }

    public static String restoreScreenRotation() throws RemoteException {
        if (!rotationWasChanged) {
            return "Rotation settings unchanged";
        }
        String result = rotationTransaction(TRANSACTION_RESTORE_ROTATION);
        rotationWasChanged = false;
        return result;
    }

}
