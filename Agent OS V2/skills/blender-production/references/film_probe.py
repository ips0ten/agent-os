"""تقرير محلي للّقطة النشطة دون حفظ أو تصيير. شغّله داخل Blender."""
import json
import bpy


def inspect(scene):
    r = scene.render
    issues = []
    camera = scene.camera
    if not camera or camera.type != 'CAMERA':
        issues.append('لا توجد كاميرا نشطة صالحة')
    if not any(layer.use for layer in scene.view_layers):
        issues.append('لا توجد طبقة عرض مفعلة')
    if r.frame_map_old != r.frame_map_new or scene.frame_step != 1:
        issues.append('راجع إعادة التوقيت أو تخطي الإطارات')
    if r.use_border or r.resolution_percentage != 100:
        issues.append('راجع حدود التصيير ونسبة الدقة')
    if any(m.camera for m in scene.timeline_markers):
        issues.append('توجد تبديلات كاميرا، افحص كل قطع على حدة')
    return dict(blender=bpy.app.version_string, engine=r.engine,
                frames=[scene.frame_start, scene.frame_end + 1],
                fps=r.fps / r.fps_base, frame=scene.frame_current,
                resolution=[r.resolution_x, r.resolution_y, r.resolution_percentage],
                lens_mm=(camera.data.lens if camera and camera.type == 'CAMERA'
                         and camera.data.type == 'PERSP' else None),
                view=scene.view_settings.view_transform,
                format=r.image_settings.file_format, review=issues)


if __name__ == '__main__':
    report = inspect(bpy.context.scene)
    print('FILM_PROBE', json.dumps(report, ensure_ascii=False), flush=True)
    if report['review']:
        raise RuntimeError('تحتاج اللقطة إلى مراجعة')
