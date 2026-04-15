import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import koreanize_matplotlib  # 별도의 설정 없이 한글 폰트를 자동 적용함


# 데이터 로드 함수
def load_data(uploaded_file):
    """
    업로드된 CSV 파일을 읽어오며 인코딩 에러(utf-8/cp949)를 처리함
    """
    try:
        # 표준 인코딩인 utf-8로 읽기 시도
        df = pd.read_csv(uploaded_file, encoding='utf-8')
    except UnicodeDecodeError:
        # 한글 윈도우 환경의 cp949 인코딩으로 재시도
        df = pd.read_csv(uploaded_file, encoding='cp949')
    return df


# 산점도 시각화 함수
def draw_scatter_plot(df, x_col, y_col, hue_col, show_reg):
    """
    데이터 타입을 체크하고, 필요시 숫자로 변환하여 산점도와 회귀선을 그림
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    # [전문가의 터치 1] 선택된 컬럼들을 복사해서 숫자로 변환 시도 (문자가 섞여있으면 NaN 처리)
    temp_df = df.copy()
    temp_df[x_col] = pd.to_numeric(temp_df[x_col], errors='coerce')
    temp_df[y_col] = pd.to_numeric(temp_df[y_col], errors='coerce')

    # 결측치(NaN)가 생긴 행은 제거 (계산 오류 방지)
    temp_df = temp_df.dropna(subset=[x_col, y_col])

    # 색상 구분 옵션 처리
    actual_hue = None if hue_col == '선택 안 함' else hue_col

    # 기본 산점도 그리기
    sns.scatterplot(data=df, x=x_col, y=y_col, hue=actual_hue, s=100, ax=ax)

    # [전문가의 터치 2] 추세선은 데이터가 숫자일 때만 실행
    if show_reg:
        try:
            sns.regplot(data=temp_df, x=x_col, y=y_col, scatter=False, color='red', ax=ax)
        except Exception as e:
            st.warning(f"추세선을 그릴 수 없습니다. (사유: {e})")

    ax.set_title(f'{x_col}와(과) {y_col}의 관계 (Scatter Plot)')
    return fig

# 메인 실행 함수
def main():
    # 웹 페이지 레이아웃 확장
    st.set_page_config(layout="wide")

    # 페이지 최상단 제목
    st.title("산점도 대상 컬럼 선택")

    # 1단계: CSV 파일 업로드
    uploaded_file = st.file_uploader("CSV 파일을 업로드해주세요", type=["csv"])

    # 파일이 업로드된 경우에만 실행
    if uploaded_file is not None:
        df = load_data(uploaded_file)

        # 화면을 왼쪽(설정창)과 오른쪽(결과창)으로 분할
        col1, col2 = st.columns([1, 2])

        with col1:
            st.write("---")
            # 업로드된 데이터의 컬럼을 동적으로 읽어와 선택지로 제공
            x_axis = st.selectbox("X축(설명 변수)", options=df.columns)

            # Y축의 기본 선택값을 두 번째 컬럼으로 설정 (컬럼이 2개 이상일 때)
            y_axis = st.selectbox("Y축(반응 변수)", options=df.columns, index=1 if len(df.columns) > 1 else 0)

            # 색상 구분 범주 선택 (선택 사항)
            hue_options = ['선택 안 함'] + list(df.columns)
            hue_col = st.selectbox("색상으로 구분할 범주 컬럼 (선택)", options=hue_options)

            # 추세선 표시 여부 결정
            show_reg = st.checkbox("추세선(회귀선) 표시")

        with col2:
            # 설정값에 따른 그래프 생성 및 출력
            chart_fig = draw_scatter_plot(df, x_axis, y_axis, hue_col, show_reg)
            st.pyplot(chart_fig)

    else:
        # 파일이 없을 때 사용자에게 보여줄 안내 메시지
        st.info("시각화를 시작하려면 상단의 업로드 버튼을 클릭하여 CSV 파일을 선택해주세요.")


if __name__ == "__main__":
    main()